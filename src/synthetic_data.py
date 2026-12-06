"""Reproducible SYNTHETIC demo data; never represents observed shipments."""
from __future__ import annotations

import numpy as np
import pandas as pd

VARIETIES = ("Sindhri", "White Chaunsa", "Anwar Ratol")


def generate_synthetic_dataset(n_shipments: int = 250, seed: int = 42):
    """Return (shipments, temperature_observations) DataFrames.

    All generated values are artificial scenarios for software demonstration,
    not estimates of actual Pakistan export operations or spoilage rates.
    """
    if not isinstance(n_shipments, int) or n_shipments < 1 or n_shipments > 10000:
        raise ValueError("n_shipments must be an integer between 1 and 10,000.")
    if not isinstance(seed, int) or seed < 0:
        raise ValueError("seed must be a non-negative integer.")

    rng = np.random.default_rng(seed)
    start = pd.Timestamp("2025-06-01T00:00:00Z")
    rows = []
    temp_rows = []
    for i in range(n_shipments):
        shipment_id = f"SYN-{i + 1:05d}"
        variety = str(rng.choice(VARIETIES))
        harvest = start + pd.Timedelta(hours=int(rng.integers(0, 24 * 75)))
        packing = harvest + pd.Timedelta(hours=float(rng.uniform(8, 30)))
        dispatch = packing + pd.Timedelta(hours=float(rng.uniform(2, 20)))
        transit_days = float(np.clip(rng.normal(8.0, 1.8), 3.0, 18.0))
        arrival = dispatch + pd.Timedelta(days=transit_days)
        quantity = float(rng.integers(5000, 20001))
        unsaleable_share = float(min(rng.beta(1.5, 25.0), 0.30))
        downgrade_share = float(rng.beta(2.0, 12.0))
        if unsaleable_share + downgrade_share > 0.35:
            downgrade_share = max(0.0, 0.35 - unsaleable_share)
        initial_price = float(rng.integers(150, 401))
        arrival_price = float(max(50, initial_price * rng.normal(0.98, 0.12)))
        salvage_price = float(min(arrival_price, arrival_price * rng.uniform(0.05, 0.35)))
        transport_cost = float(rng.integers(25000, 90001))
        cold_cost = float(rng.integers(5000, 25001))
        disruption_cost = float(rng.choice([0, 0, 0, 5000, 12000, 25000]))

        rows.append({
            "shipment_id": shipment_id,
            "variety": variety,
            "origin": "Multan, Pakistan",
            "destination": "Karachi, Pakistan",
            "harvest_datetime": harvest.isoformat(),
            "packing_datetime": packing.isoformat(),
            "dispatch_datetime": dispatch.isoformat(),
            "arrival_datetime": arrival.isoformat(),
            "quantity_kg": round(quantity, 2),
            "unsaleable_kg": round(quantity * unsaleable_share, 2),
            "downgraded_kg": round(quantity * downgrade_share, 2),
            "initial_price_pkr_per_kg": round(initial_price, 2),
            "arrival_price_pkr_per_kg": round(arrival_price, 2),
            "salvage_price_pkr_per_kg": round(salvage_price, 2),
            "transport_cost_pkr": round(transport_cost, 2),
            "cold_chain_cost_pkr": round(cold_cost, 2),
            "other_disruption_cost_pkr": round(disruption_cost, 2),
            "currency": "PKR",
            "record_source": "SYNTHETIC_DEMO_ONLY",
            "quality_assessment_method": "Artificial beta-distributed scenario; not an inspection",
            "data_status": "SYNTHETIC_NOT_OBSERVED",
        })

        # Artificial reefer-air readings, not pulp-temperature measurements.
        for hour in (0, 24, 72, int(transit_days * 24)):
            observed_at = dispatch + pd.Timedelta(hours=hour)
            temp_rows.append({
                "shipment_id": shipment_id,
                "observation_datetime": observed_at.isoformat(),
                "temperature_c": round(float(np.clip(rng.normal(12.0, 2.0), 5.0, 20.0)), 2),
                "sensor_location": "SIMULATED_REEFER_AIR",
                "sensor_id": "SYNTHETIC_SENSOR",
                "measurement_source": "Artificial scenario generated for software testing",
                "data_status": "SYNTHETIC_NOT_OBSERVED",
            })

    return pd.DataFrame(rows), pd.DataFrame(temp_rows)


if __name__ == "__main__":
    from pathlib import Path
    output = Path("data")
    output.mkdir(exist_ok=True)
    shipments, temperatures = generate_synthetic_dataset()
    shipments.to_csv(output / "synthetic_demo_shipments.csv", index=False)
    temperatures.to_csv(output / "synthetic_demo_temperature_observations.csv", index=False)
    print(f"Generated {len(shipments)} synthetic shipments and {len(temperatures)} synthetic temperature rows.")
    print("WARNING: synthetic demo data only; not real shipment records or empirical evidence.")
