# Export Risk Simulator & Financial Analysis

An interactive Streamlit dashboard for exploring Pakistan's fruit export supply chain, shipment-quality risks and simplified financial outcomes across ten fruit categories.

## Run locally

1. Install Python 3.10 or later.
2. Clone this repository.
3. Install dependencies: `pip install -r requirements.txt`
4. Start the dashboard: `streamlit run App.py`

## Dashboard sections

- **Export Dashboard:** select a fruit, set quantity, prices, destination and route conditions, then run a shipment-risk scenario.
- **Fruit Library:** browse ten fruit profiles with images, features, growing regions, harvest windows, indicative shelf life, export windows and handling notes.
- **Financial Analysis:** review estimated revenue, procurement and logistics costs, profit/loss, margin and quality-grade revenue.

The technical modelling pages have been removed from the Streamlit navigation. The simulation engine remains in `src/` and runs behind the business-facing dashboard.

## Fruit coverage

Mango, Kinnow/Citrus, Dates, Banana, Guava, Apple, Grapes, Apricot, Peach and Pomegranate.

The list is a practical selection of major Pakistani fruit crops with export relevance. It is **not a statistically verified ranking of the ten highest export-value fruits**. Rankings change by fiscal year and trade-code aggregation. Some national trade classifications group multiple fruits together.

## Data integrity and limitations

- Harvest calendars, shelf-life ranges and handling notes are indicative horticultural planning guidance. Cultivar, district, maturity, post-harvest treatment, storage temperature, humidity and transport conditions can materially change them.
- Fruit-specific procurement/export prices in `data/fruits_catalog.json` are editable **illustrative planning assumptions**, not current market quotations or official statistics.
- The model's fruit sensitivity multipliers, deterioration coefficients, disruption assumptions and policy effects are scenario parameters, not validated fruit-specific shelf-life kinetics.
- Financial outputs are estimates from user-entered assumptions. They are not accounting statements and exclude taxes, duties, commissions, financing, insurance, exchange-rate exposure and any costs not entered.
- Do not treat simulated outcomes as observed shipment records or measured spoilage rates. Calibrate the model against verified shipment-level timestamps, logger/pulp-temperature records, inspections, prices and costs before using it for operational decisions.
- A displayed cold-chain air temperature is not a measurement of fruit pulp temperature.

## Research starting points

- [Pakistan Bureau of Statistics – External Trade Statistics](https://www.pbs.gov.pk/external-trade-statistics/)
- [Trade Development Authority of Pakistan – Agro & Food](https://agro.tdap.gov.pk/)
- [Pakistan Economic Survey 2024–25](https://finance.gov.pk/survey/chapter_25/2_Agriculture.pdf)
- [FAOSTAT](https://www.fao.org/faostat/)
- [Pakistan Trade Information Portal](https://www.tipp.gov.pk/)

## Tests

```bash
python -m unittest discover -s tests -v
```

Passing software tests confirms code behaviour only; it does not validate model assumptions against real export outcomes.

## Deploy on Streamlit Community Cloud

1. Open https://share.streamlit.io/ and sign in with GitHub.
2. Select this repository, branch `main`, and main file path `App.py`.
3. Deploy.
