# Export Risk Simulator & Financial Analysis

A multi-fruit Streamlit platform for Pakistani fruit exporters. The dashboard supports twenty fruit categories, fruit-specific handling information, shipment-risk scenarios and financial analysis.

## Run locally
```bash
pip install -r requirements.txt
streamlit run App.py
```

## Dashboard
- **Export Dashboard:** choose any supported fruit, set shipment quantity, purchase/selling prices, route duration, temperature and disruption assumptions.
- **Fruit Library:** photographs, characteristics, producing regions, harvest windows, indicative shelf life, export windows and handling guidance for twenty fruits.
- **Financial Analysis:** estimated sales revenue, procurement and logistics costs, disruption costs, profit/loss and margin.
- **Risk Simulation:** Monte Carlo comparison of baseline operations, faster transport, improved cold chain, backup logistics and a combined strategy.

## Fruit coverage
Mango, Kinnow/Citrus, Dates, Banana, Guava, Apple, Grapes, Apricot, Peach, Pomegranate, Lychee, Plum, Cherry, Muskmelon, Watermelon, Fig, Strawberry, Persimmon, Loquat and Ber (Indian Jujube).

This is a practical selection of twenty Pakistani-grown fruits with export relevance, not a certified annual export-value ranking. Several are niche or seasonal crops rather than leading export commodities; inclusion does not imply they rank among Pakistan's top twenty by export value. Rankings vary with fiscal year and HS-code grouping.

## Important assumptions
- Planning prices are editable example assumptions, not live market quotations or official price series.
- Harvest windows, shelf-life ranges and handling recommendations are indicative; cultivar, maturity, post-harvest treatment, humidity and temperature matter.
- Fruit sensitivity multipliers and deterioration coefficients are scenario parameters, not validated shelf-life kinetics.
- Monte Carlo outputs are simulated outcomes, not actual shipment records. Calibrate with shipment-level observations before operational use.
- Financial estimates exclude costs not entered, including taxes, duties, commissions, finance, insurance and exchange-rate changes.

## Data sources
- [Pakistan Bureau of Statistics – External Trade Statistics](https://www.pbs.gov.pk/external-trade-statistics/)
- [Trade Development Authority of Pakistan – Agro & Food](https://agro.tdap.gov.pk/)
- [Pakistan Economic Survey 2024–25](https://finance.gov.pk/survey/chapter_25/2_Agriculture.pdf)
- [FAOSTAT](https://www.fao.org/faostat/)
- [Pakistan Trade Information Portal](https://www.tipp.gov.pk/)

## Tests
```bash
python -m unittest discover -s tests -v
```

## Deploy
On Streamlit Community Cloud, select this repository, branch `main`, and main file `App.py`.
