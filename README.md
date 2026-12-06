# Mango Export Supply Chain Disruption & Financial Loss Simulator

An interactive Streamlit prototype exploring how disruptions in Pakistan's mango export supply chain can affect shipment quantity and estimated financial loss.

**Varieties in scope:** Sindhri, White Chaunsa and Anwar Ratol.

## Run locally

1. Install Python 3.10 or later.
2. Clone this repository.
3. Install dependencies: `pip install -r requirements.txt`
4. Start the dashboard: `streamlit run app.py`

## Current features

- Shipment inputs: variety, supply-chain stage, disruption type and shipment size.
- Scenario-based affected-quantity percentage.
- Estimated product loss, salvage recovery and additional disruption costs.
- Scenario comparison chart.
- CSV download of the current scenario.

## Data integrity

Default dashboard values are editable demonstration inputs, **not verified industry statistics**. Replace them with documented observations or clearly labelled assumptions.

Keep evidence types separate:
1. Official statistics (government or international trade records).
2. Published research (peer-reviewed studies and technical reports).
3. Public procedures (official export, phytosanitary and customs requirements).
4. Estimates (indirectly inferred values).
5. Synthetic scenarios (values used only to test the simulator).

For every collected value, record its source URL, publication/access date, unit, geographic coverage and data status.

### HS code warning

International HS-6 code 080450 groups guavas, mangoes and mangosteens. Do not describe HS-6 totals as mango-only exports. Check the relevant Pakistan national tariff line in official PBS data before reporting mango export totals.

## Research starting points

- Pakistan Bureau of Statistics — External Trade Statistics: https://www.pbs.gov.pk/external-trade-statistics/
- Pakistan Trade Information Portal: https://www.tipp.gov.pk/
- TIPP mango export procedure: https://tipp.gov.pk/ur-pk/site/display/231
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
