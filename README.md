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

By default, it requests data from 2020-01-01 through yesterday and writes `data/raw/multan_daily_weather.csv` and `data/raw/karachi_daily_weather.csv`.

**Important limitation:** these are outdoor/reanalysis weather observations, not measurements of mango pulp, cold-room air or the inside of an export container. They provide regional weather context only.

## Current features

- Interactive shipment and market-risk assumptions for three mango varieties.
- **Three-stage route model:** Multan-to-Karachi inland transport, Karachi port handling/dwell, and Karachi-to-UAE sea transit.
- Separate base durations and temperature assumptions for inland/port ambient exposure and sea-leg reefer air.
- Aggregate stochastic delay mean and variance allocated across route stages (50% inland, 30% port, 20% sea); faster-transport policies reduce delay in route order without producing negative stage delays.
- Route-wide compound-Poisson disruption time allocated proportionally to base stage duration (using the documented stage shares if all base durations are zero); common random events are thinned by policy for paired comparisons.
- Cumulative stage-specific temperature/time deterioration hazard; stage exposures are summed into a shipment-level event probability.
- Geometric Brownian motion market-price diffusion using each simulated shipment's total route horizon.
- Expected loss, 95% VaR/CVaR, unsaleable and downgraded quantity.
- Comparison of five illustrative operating policies.
- Seven-parameter one-at-a-time sensitivity analysis, including separate inland/port and sea-leg temperatures; route-time sensitivity scales all three stages proportionally.
- Synthetic demo data, numerical verification, CSV exports and a deterministic loss calculator.

## Route model: assumptions and equations

For each shipment, route time is the sum of stage times:

`T = T_inland + T_port + T_sea`

Each stage time includes its base duration, its stochastic delay component, and a proportional share of route-wide disruption time. The configured aggregate delay mean is allocated using stage shares `(0.50, 0.30, 0.20)`; its standard deviation is allocated using the square roots of those shares so independent stage variances sum to the configured aggregate variance. These shares are transparent model assumptions, not measured route statistics.

Inland and port temperature inputs represent ambient exposure assumptions. Sea temperature represents an assumed reefer-air condition. Neither is a measured mango pulp temperature. Deterioration event probability uses cumulative stage hazard:

`P(event) = 1 - exp(-sum_j lambda_j * T_j)`

where each stage hazard depends on its assumed temperature and duration. The hazard coefficients and variety multipliers remain illustrative placeholders and are not validated shelf-life kinetics. Conditional unsaleable and downgraded shares are also illustrative.

The faster-transport policy allocates its fixed time saving in route order (inland first, then port, then sea), with a zero floor. Cold-chain policies reduce assumed temperatures at all stages. These are scenario definitions, not measured intervention performance.

## Data integrity

Default dashboard values are editable demonstration inputs, **not verified industry statistics**. Keep official statistics, published research, estimates, observed shipment data and synthetic scenarios separately labelled. Record source URL, publication/access date, unit, geographic coverage and data status for every collected value.

Do not report international HS-6 code `080450` as mango-only exports: it aggregates guavas, mangoes and mangosteens. Pakistan's national tariff has more detailed PCT codes; verify the edition for the relevant trade year.

## Research starting points

- Pakistan Bureau of Statistics: https://www.pbs.gov.pk/external-trade-statistics/
- Pakistan Trade Information Portal: https://www.tipp.gov.pk/
- FAOSTAT: https://www.fao.org/faostat/
- Open-Meteo Historical Weather API: https://open-meteo.com/en/docs/historical-weather-api
- ISHS mango postharvest research: https://ishs.org/ishs-article/1183_58/

Research findings are context-specific. Check variety, maturity, temperature, duration and study conditions before applying any finding to current shipments.

## Tests

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs the test suite on pushes and pull requests. Passing tests and numerical verification check software/math behaviour only; they do not validate the model against real shipment outcomes.

## Critical limitations and next research steps

The current model is not empirically validated. Stage delay shares, stage temperature assumptions, deterioration coefficients, variety multipliers, disruption intensity/severity, price parameters and intervention costs require calibration. Obtain route- and season-specific shipment timestamps, port dwell records, logger/pulp-temperature data, variety/maturity-specific inspection outcomes, dated destination-market prices and observed intervention costs. Fit parameters and perform chronological out-of-sample validation before claiming predictive accuracy. Outdoor weather and reefer-air assumptions must not be substituted for pulp-temperature observations.

The model does not yet represent correlated weather/port events, insurance, exchange-rate risk, taxes, financing or contract penalties.


## Synthetic demonstration data

The optional dashboard expander can generate synthetic shipment and simulated reefer-air temperature CSVs. To generate them from the command line:

```bash
python -m src.synthetic_data
```

Every generated row is labelled synthetic and is for software demonstration/testing only. It is not an exporter record, observed sensor reading, mango pulp temperature, inspection outcome or empirical evidence. Do not use it to claim predictive accuracy.

## Trade-code safeguard

The dashboard warns against treating international HS-6 `080450` as mango-only exports because it aggregates guavas, mangoes and mangosteens. Pakistan's FY 2025-26 tariff distinguishes, among others, `08045010` guavas, `08045020` mangoes, `08045030` mangosteens, `08045040` frozen mango and `08045050` mango pulp. Always check the tariff edition that applies to the reporting year.

Sources: [FBR Pakistan Customs Tariff FY 2025-26](https://download1.fbr.gov.pk/Docs/20258111683941732Tariff-2025-26.pdf), [Pakistan Trade Information Portal](https://tipp.gov.pk/).

## Deploy on Streamlit Community Cloud

1. Open https://share.streamlit.io/ and sign in with GitHub.
2. Select this repository, branch `main`, and main file path `app.py`.
3. Deploy.
