"""Collect free public weather observations for the mango export project.

This collector downloads daily weather observations for Multan and Karachi from
the Open-Meteo Historical Weather API. It does NOT estimate mango spoilage or
claim that outdoor weather equals shipment/pulp temperature.
"""
from __future__ import annotations

import argparse
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable

import pandas as pd
import requests

API_URL = "https://archive-api.open-meteo.com/v1/archive"
PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_ROOT / "data" / "raw"

CITIES: dict[str, tuple[float, float]] = {
    "Multan": (30.1575, 71.5249),
    "Karachi": (24.8607, 67.0011),
}

DAILY_VARIABLES = [
    "temperature_2m_max",
    "temperature_2m_min",
    "temperature_2m_mean",
    "precipitation_sum",
]


def collect_weather(
    city: str,
    latitude: float,
    longitude: float,
    start_date: date,
    end_date: date,
    session: requests.Session | None = None,
) -> Path:
    """Download daily weather observations and save them as a provenance-rich CSV."""
    if start_date > end_date:
        raise ValueError("start_date must be on or before end_date")

    client = session or requests.Session()
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "daily": ",".join(DAILY_VARIABLES),
        "timezone": "Asia/Karachi",
    }

    response = client.get(API_URL, params=params, timeout=90)
    response.raise_for_status()
    payload = response.json()

    if "daily" not in payload or "time" not in payload["daily"]:
        raise ValueError(f"Unexpected API response for {city}: daily observations missing")

    frame = pd.DataFrame(payload["daily"])
    if frame.empty:
        raise ValueError(f"No weather records returned for {city}")

    collected_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    frame.insert(1, "city", city)
    frame["latitude"] = latitude
    frame["longitude"] = longitude
    frame["timezone"] = payload.get("timezone", "Asia/Karachi")
    frame["source_name"] = "Open-Meteo Historical Weather API"
    frame["source_url"] = response.url
    frame["collected_at_utc"] = collected_at
    frame["data_status"] = "observed_weather"
    frame["usage_note"] = (
        "Outdoor/reanalysis weather; not measured mango or shipment temperature."
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / f"{city.lower()}_daily_weather.csv"
    temporary_path = output_path.with_suffix(".csv.tmp")
    frame.to_csv(temporary_path, index=False)
    temporary_path.replace(output_path)
    return output_path


def parse_args() -> argparse.Namespace:
    yesterday = date.today() - timedelta(days=1)
    parser = argparse.ArgumentParser(
        description="Collect free historical daily weather for Multan and Karachi."
    )
    parser.add_argument("--start-date", type=date.fromisoformat, default=date(2020, 1, 1))
    parser.add_argument("--end-date", type=date.fromisoformat, default=yesterday)
    parser.add_argument(
        "--cities",
        nargs="+",
        choices=sorted(CITIES),
        default=list(CITIES),
        help="Cities to collect (default: Multan Karachi).",
    )
    parser.add_argument("--pause", type=float, default=1.0, help="Seconds between requests.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.pause < 0:
        raise ValueError("--pause cannot be negative")

    failures: list[str] = []
    for index, city in enumerate(args.cities):
        latitude, longitude = CITIES[city]
        try:
            saved_path = collect_weather(
                city, latitude, longitude, args.start_date, args.end_date
            )
            print(f"[OK] {city}: saved {saved_path}")
        except (requests.RequestException, ValueError, KeyError) as exc:
            failures.append(f"{city}: {exc}")
            print(f"[ERROR] {city}: {exc}")
        if index < len(args.cities) - 1:
            time.sleep(args.pause)

    if failures:
        raise SystemExit("Some downloads failed:\n" + "\n".join(failures))


if __name__ == "__main__":
    main()
