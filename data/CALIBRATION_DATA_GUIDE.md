# Shipment data collection and model calibration guide

## Purpose

These templates collect the minimum evidence needed to estimate and validate the simulator's assumptions. They contain headers only; **no synthetic or fabricated shipment observations are included**.

## 1. Shipment-level file

File: `shipment_calibration_template.csv`

| Column | Meaning | Unit / format |
|---|---|---|
| shipment_id | Anonymous unique shipment identifier | Text; do not use customer names |
| variety | Commercial variety as recorded by exporter | Sindhri, White Chaunsa, Anwar Ratol, or source wording |
| origin / destination | Actual shipment locations | Text |
| harvest_datetime through arrival_datetime | Actual milestone timestamps | ISO 8601 recommended, with timezone |
| quantity_kg | Quantity dispatched | kg |
| unsaleable_kg | Quantity assessed as unsaleable at arrival | kg |
| downgraded_kg | Quantity sold at a lower grade/price | kg; keep separate from unsaleable |
| initial_price_pkr_per_kg | Price at dispatch / agreed baseline | PKR/kg; document which definition is used |
| arrival_price_pkr_per_kg | Realized or assessed arrival market price | PKR/kg; document whether realized or quoted |
| salvage_price_pkr_per_kg | Recovery price for unsaleable/affected product | PKR/kg |
| transport_cost_pkr, cold_chain_cost_pkr, other_disruption_cost_pkr | Actual shipment costs | PKR |
| currency | Currency used for prices and costs | ISO 4217 code, e.g. PKR |
| record_source | Provenance of the record | Internal ledger, invoice, inspection, etc. |
| quality_assessment_method | How quality loss was assessed | Inspection protocol / grading standard |

## 2. Temperature observations file

File: `temperature_observations_template.csv`

Record each sensor observation as a separate row. Link it to the anonymous `shipment_id`.

- `observation_datetime`: timestamp with timezone.
- `temperature_c`: measured temperature in °C.
- `sensor_location`: for example pulp, carton, reefer air, or ambient. These are not interchangeable.
- `sensor_id`: anonymized device identifier.
- `measurement_source`: logger export, manual reading, or other traceable source.

**Important:** ambient outdoor weather is not a substitute for pulp temperature or reefer/container temperature. Preserve the sensor location exactly as recorded.

## 3. Data quality checks before calibration

1. Shipment IDs must be unique in the shipment file.
2. Arrival must not precede dispatch; packing must not precede harvest where those timestamps are known.
3. Quantity, prices, costs, and measured temperatures must be non-negative.
4. Unsaleable and downgraded quantities must each be non-negative and their sum must not exceed dispatched quantity.
5. Keep missing values blank; do not replace missing measurements with zero.
6. Keep currency, timezone, grade definitions, and measurement method consistent or document conversions.
7. Preserve source documents and audit trail outside the public repository. Do not upload names, phone numbers, addresses, invoices, or commercially sensitive identifiers.

## 4. How the data will be used

- **Transit delay:** fit route- and season-specific transit-time distributions from dispatch/arrival timestamps.
- **Deterioration:** estimate quality-loss relationships using actual sensor temperatures, exposure duration, variety, and inspection outcomes.
- **Price process:** estimate price changes from dated, comparable market or transaction observations. Do not infer a time series from a single starting and ending price.
- **Disruption jumps:** estimate event frequency and severity from timestamped incident records and associated extra days/costs.
- **Policy evaluation:** compare actual intervention costs and outcomes where comparable shipments exist.

## 5. Validation protocol

Do not fit and evaluate on the same shipments only. Reserve a chronological holdout period or a separate set of shipments. Report sample size, missingness, route/season coverage, error metrics, and uncertainty intervals. Compare predictions with a simple baseline before claiming improvement.

## 6. Minimum useful starting dataset

A small dataset can help test ingestion but is not enough to establish generalizable performance. Aim to collect multiple seasons, routes, varieties, and shipment conditions. The required sample size should be decided after inspecting variability and the intended precision; do not claim a universal minimum without a power or precision analysis.

## Current model status

The simulator's current deterioration coefficients, variety sensitivity multipliers, delay assumptions, disruption intensity, price drift/volatility, and intervention costs remain illustrative until estimated and independently validated from appropriate observations.
