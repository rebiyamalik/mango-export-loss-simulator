# Synthetic demonstration data notice

The repository includes a generator at `src/synthetic_data.py`. Run it from the repository root:

```bash
python -m src.synthetic_data
```

It creates:
- `data/synthetic_demo_shipments.csv`
- `data/synthetic_demo_temperature_observations.csv`

**These files contain artificial records only.** They are generated from illustrative distributions for demonstrating data ingestion, charts, validation checks and reproducibility. They are not records from exporters, farms, logistics companies, cold stores, sensors, invoices or inspections. They must not be cited as empirical evidence or used to claim that the model predicts real spoilage.

Every row is marked `SYNTHETIC_NOT_OBSERVED`. Shipment routes, timestamps, prices, quantities, quality outcomes, costs and temperature values are artificial. The temperature series is simulated reefer-air context and is not mango pulp temperature.

The generator uses a fixed default seed (42) so outputs can be reproduced. Change the seed to create another demonstration sample. The generator's distributions are software-testing assumptions, not fitted Pakistan mango-export distributions.

Use `shipment_calibration_template.csv` and `temperature_observations_template.csv` for actual, permissioned and anonymized observations. Keep observed and synthetic files separate.
