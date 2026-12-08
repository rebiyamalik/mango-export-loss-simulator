"""Download and validate real fruit photographs into assets/fruits/.

Run from the repository root:
    python scripts/download_fruit_photos.py

The script uses the Wikimedia Commons file pages configured in data/fruits_catalog.json,
stores optimized JPEG copies locally, and records author/licence/source metadata.
"""
from __future__ import annotations

import json
import re
import sys
from io import BytesIO
from pathlib import Path
from urllib.parse import unquote, urlparse

import requests
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "fruits_catalog.json"
OUTPUT_DIR = ROOT / "assets" / "fruits"
CREDITS_FILE = OUTPUT_DIR / "photo_credits.json"
HEADERS = {
    "User-Agent": "PakistanFruitExportSimulator/1.0 (educational project; local photo setup)"
}
SESSION = requests.Session()
SESSION.headers.update(HEADERS)


def commons_metadata(photo_url: str) -> dict:
    parsed = urlparse(photo_url)
    if "wikimedia.org" not in parsed.netloc.lower():
        raise ValueError("Only Wikimedia Commons photo sources are currently supported.")
    match = re.search(r"/Special:FilePath/(.+)$", unquote(parsed.path), flags=re.I)
    if match:
        title = "File:" + match.group(1)
    else:
        title = "File:" + unquote(parsed.path.rsplit("/", 1)[-1])
    response = SESSION.get(
        "https://commons.wikimedia.org/w/api.php",
        params={
            "action": "query",
            "format": "json",
            "titles": title,
            "prop": "imageinfo",
            "iiprop": "url|extmetadata",
            "iiurlwidth": 1400,
        },
        timeout=30,
    )
    response.raise_for_status()
    pages = response.json().get("query", {}).get("pages", {})
    page = next(iter(pages.values()), {})
    if "missing" in page:
        raise ValueError(f"Commons file not found: {title}")
    info = (page.get("imageinfo") or [{}])[0]
    image_url = info.get("thumburl") or info.get("url")
    if not image_url:
        raise ValueError(f"No downloadable image URL for {title}")
    ext = info.get("extmetadata") or {}

    def plain(key: str) -> str:
        value = ext.get(key, {}).get("value", "")
        return re.sub(r"<[^>]+>", "", str(value)).strip()

    return {
        "title": page.get("title", title),
        "image_url": image_url,
        "source_page": info.get("descriptionurl", photo_url),
        "author": plain("Artist") or "Author not listed on Commons file page",
        "license": plain("LicenseShortName") or "Check source page for licence",
        "license_url": plain("LicenseUrl"),
    }


def save_photo(name: str, record: dict) -> dict:
    photo_url = str(record.get("photo_url") or "").strip()
    if not photo_url:
        raise ValueError("No photo_url is configured")
    metadata = commons_metadata(photo_url)
    response = SESSION.get(metadata["image_url"], timeout=45)
    response.raise_for_status()
    image = Image.open(BytesIO(response.content))
    image.load()
    if image.width < 250 or image.height < 250:
        raise ValueError(f"Image resolution too small: {image.size}")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    old_path = str(record.get("image") or "")
    stem = Path(old_path).stem or re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
    destination = OUTPUT_DIR / f"{stem}.jpg"
    image.convert("RGB").save(destination, "JPEG", quality=88, optimize=True)
    # Verify the written file, not only the downloaded response.
    with Image.open(destination) as check:
        check.verify()
    return {
        "file": destination.relative_to(ROOT).as_posix(),
        "source_page": metadata["source_page"],
        "author": metadata["author"],
        "license": metadata["license"],
        "license_url": metadata["license_url"],
    }


def main() -> int:
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    credits = {}
    failures = []
    for name, record in catalog.items():
        try:
            credits[name] = save_photo(name, record)
            record["image"] = credits[name]["file"]
            record["image_type"] = "photograph"
            record["image_credit"] = (
                f"{credits[name]['author']} · {credits[name]['license']} · "
                f"{credits[name]['source_page']}"
            )
            print(f"[OK] {name}: {credits[name]['file']}")
        except Exception as exc:
            failures.append((name, str(exc)))
            print(f"[FAILED] {name}: {exc}")

    CATALOG.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    CREDITS_FILE.write_text(json.dumps(credits, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\nDownloaded {len(credits)} of {len(catalog)} fruit photographs.")
    if failures:
        print("Failed items:")
        for name, reason in failures:
            print(f" - {name}: {reason}")
        print("Fix the listed source links and run this script again.")
        return 1
    print("All local photographs are ready. Commit assets/fruits/, photo_credits.json, and data/fruits_catalog.json.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
