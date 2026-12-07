# Mango Export Supply Chain Disruption & Financial Loss Simulator

An interactive Streamlit prototype exploring how disruptions in Pakistan's mango export supply chain can affect shipment quantity and estimated financial loss.

**Varieties in scope:** Sindhri, White Chaunsa and Anwar Ratol.

## Run locally

1. Install Python 3.10 or later.
2. Clone this repository.
3. Install dependencies: `pip install -r requirements.txt`
4. Start the dashboard: `streamlit run app.py`

## Free automated data collection

The repository includes a free weather-data collector. It downloads daily historical weather observations for Multan and Karachi from the Open-Meteo Historical Weather API. No API key, paid subscription or manual CSV download is required.

Run from the repository root:

```bash
python -m pip install -r requirements.txt
python -m src.data_collector
```

By default, it requests data from 2020-01-01 through yesterday and writes:

- `data/raw/multan_daily_weather.csv`
- `data/raw/karachi_daily_weather.csv`

Optional examples:

```bash
python -m src.data_collector --start-date 2022-01-01 --end-date 2025-12-31
python -m src.data_collector --cities Multan
```

The CSVs include the source URL, collection timestamp, coordinates and a data-status label. Generated CSV files are kept out of Git so the repository does not accumulate large or frequently changing data files.

**Important limitation:** these are outdoor/reanalysis weather observations, not measurements of mango pulp, cold-room air or the inside of an export container. They can provide regional weather context, but must not be used as direct shipment-temperature readings or as proof of mango spoilage. The collector does not invent spoilage rates.

## Current features

- Interactive shipment and market-risk assumptions for three mango varieties.
- Monte Carlo simulation of transport delays, temperature/time deterioration, market-price diffusion and compound-Poisson disruption events.
- Expected loss, 95% Value at Risk (VaR), 95% Conditional Value at Risk (CVaR), unsaleable quantity and downgraded quantity.
- Comparison of five illustrative operating policies, with policy costs and estimated avoided losses.
- One-at-a-time sensitivity analysis for delay, ambient temperature, price volatility, disruption frequency, market price and base transit time, with a ranked impact chart and CSV export.
- Downloadable policy-comparison CSV and simulated loss-distribution chart.
- Optional synthetic shipment and simulated reefer-air dataset generator, with downloadable CSVs and explicit synthetic-data labels.
- A separate deterministic affected-quantity loss calculator.
- Trade-code classification safeguard to avoid treating HS-6 080450 as mango-only exports.

## Data integrity

Default dashboard values are editable demonstration inputs, **not verified industry statistics**. Replace them with documented observations or clearly labelled assumptions.

Keep evidence types separate:
1. Official statistics (government or international trade records).
2. Published research (peer-reviewed studies and technical reports).
3. Public procedures (official export, phytosanitary and customs requirements).
4. Estimates (indirectly inferred values).
5. Synthetic scenarios (values used only to test the simulator).

For every collected value, record its source URL, publication/access date, unit, geographic coverage and data status.

### HS/PCT code safeguard

Do not report international HS-6 code `080450` as mango-only exports. It is an aggregate for guavas, mangoes and mangosteens.

Pakistan's national tariff provides more detailed PCT codes. The FBR Customs Tariff FY 2025-26 lists:
- `08045010` — Guavas
- `08045020` — Mangoes
- `08045030` — Mangosteens
- `08045040` — Frozen mango
- `08045050` — Mango pulp
- `08045090` — Other (not confirmed mango)

The code in `src/trade_code_classifier.py` classifies these codes, accepts TIPP-style trailing zeroes, and raises an error if an aggregate, guava, mangosteen, unknown or unverified code is passed to `require_mango_specific_code()`. Use the PCT tariff edition applicable to the trade year and retain the original code and source with every record. Do not assume the current code structure applies unchanged to every historical year.

Sources: [FBR Pakistan Customs Tariff FY 2025-26](https://download1.fbr.gov.pk/Docs/20258111683941732Tariff-2025-26.pdf) and [TIPP commodity records](https://tipp.gov.pk/).

## Research starting points

- Pakistan Bureau of Statistics — External Trade Statistics: https://www.pbs.gov.pk/external-trade-statistics/
- Pakistan Trade Information Portal: https://www.tipp.gov.pk/
- TIPP mango export procedure: https://tipp.gov.pk/ur-pk/site/display/231
- FAOSTAT: https://www.fao.org/faostat/
- Open-Meteo Historical Weather API: https://open-meteo.com/en/docs/historical-weather-api
- ISHS mango value-chain and postharvest research: https://ishs.org/ishs-article/1183_58/

Research findings are context-specific and may be historical. Check variety, maturity, temperature, duration and study conditions before applying a study result to current shipments.

## Deploy on Streamlit Community Cloud

1. Open https://share.streamlit.io/ and sign in with GitHub.
2. Select this repository, branch `main`, and main file path `app.py`.
3. Deploy.

GitHub stores the code; Streamlit Community Cloud runs the Python app.

## Model scope and limitations

The current calculator uses:

`Estimated loss = affected quantity × selling price − salvage recovery + additional disruption costs`

It does not yet model insurance, taxes, financing, contract penalties, quality discounts on unaffected fruit, exchange-rate changes or time-dependent deterioration. Add these only when reliable inputs and a defensible method are available.


## Advanced stochastic risk engine

The dashboard now includes a Monte Carlo policy-comparison prototype:
- Non-negative stochastic transit delays (gamma distribution parameterized by the requested mean and standard deviation).
- Temperature/time-driven deterioration event probability with variety sensitivity placeholders.
- Geometric Brownian motion market-price diffusion using each simulated shipment's transit horizon.
- Compound-Poisson disruption shocks for extra days and costs.
- Monte Carlo expected loss, 95% VaR, empirical 95% CVaR/Expected Shortfall (fractional tail weighting), spoilage probability, quality downgrade, avoided unsaleable quantity and net savings.
- Paired random-number streams: policies share baseline shipment-delay scenarios, temperature noise, quality random draws and market-price shocks; the fixed transport-time reduction is applied shipment by shipment. Disruption events are paired using shared candidate Poisson events, event severities and policy-specific thinning, preserving each policy's target Poisson intensity. This improves comparability but does not make the model empirically validated.
- Five illustrative operating policies for repeatable comparison.
- One-at-a-time sensitivity analysis perturbs six inputs around the current baseline, holding all other inputs fixed. Low/base/high expected-loss results are ranked by maximum absolute change and can be downloaded as CSV. These are scenario ranges, not confidence intervals or empirically estimated parameter uncertainty.

Run tests:

```bash
python -m unittest discover -s tests -v
```

**Critical calibration warning:** coefficients, variety sensitivity multipliers, disruption probabilities, price volatility and policy costs currently include illustrative assumptions. They are engineering placeholders to make the model executable, not empirically estimated Pakistan mango parameters. The deterioration model is a simplified hazard formulation, not a validated shelf-life/diffusion model. For research-grade validation, obtain shipment-level logger/pulp-temperature records, actual transit-time distributions, variety- and maturity-specific quality observations, dated market-price series and observed intervention costs. Fit parameters, document uncertainty and perform out-of-sample validation before claiming predictive accuracy. Ambient outdoor weather must not be substituted for shipment pulp temperature.


## Synthetic demonstration dataset (not empirical data)

The dashboard includes an optional synthetic-data generator. It creates artificial shipment and simulated reefer-air rows for demonstrating ingestion, downloads, repeatability and software tests. Run it from the repository root:

```bash
python -m src.synthetic_data
```

The generated CSVs are written under `data/`. Every row is labelled `SYNTHETIC_NOT_OBSERVED`; they are not exporter records, sensor readings, inspections, or observed prices/costs. The simulated temperature is not mango pulp temperature. The artificial distributions are not fitted to Pakistan's mango export population. Do not cite these rows as research evidence or use them to claim predictive accuracy. See [the synthetic-data notice](data/SYNTHETIC_DATA_NOTICE.md).

## Reproducible checks

Run all unit tests:

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs the test suite on pushes and pull requests. Passing unit tests checks code behaviour only; it does not validate the model against real shipment outcomes.


## Numerical model verification (not empirical validation)

The dashboard includes reproducible numerical checks for:
- Gamma transit-delay sample mean and standard deviation against configured moments.
- Compound-Poisson disruption event intensity against its configured expected count.
- Geometric Brownian motion sample mean against its theoretical arithmetic expectation.
- Monotonicity of the deterioration hazard when transit time or temperature increases.
- Expected loss and 95% CVaR against a hand-computable deterministic fixture.

Open **Numerical model verification** in the dashboard and run the checks; the report can be downloaded as CSV. The checks are seeded and repeatable, and test mathematical implementation behaviour only. A PASS does **not** mean the model is calibrated to real shipments, and it does not establish predictive accuracy. Real-world validation still requires observed shipment outcomes and an out-of-sample holdout period.
