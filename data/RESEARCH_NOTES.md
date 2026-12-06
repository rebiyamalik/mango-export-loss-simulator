# Research data notes

## Verified national mango export totals

The first two rows in `data/export_statistics.csv` were transcribed from the Pakistan Bureau of Statistics' *Annual Analytical Report on Trade Statistics of Pakistan FY2023-24*, fruit export section (Table 24):

- FY2022-23: US$86 million; 108,622 metric tonnes.
- FY2023-24: US$117 million; 143,404 metric tonnes.

The report presents export value in whole USD millions and quantity in metric tonnes. The CSV converts metric tonnes to kilograms and the rounded value to whole USD for consistent numeric fields. Do not imply greater precision than the source provides.

Source PDF: https://www.pbos.gov.pk/wp-content/uploads/2020/07/Annual-Analytical-Report-on-Trade-Statistics-of-Pakistan-FY2023-24.pdf

## What this dataset does not establish

- These are national mango totals, not cultivar-wise figures.
- They do not provide a variety split for Sindhri, White Chaunsa or Anwar Ratol.
- They do not provide loss rates, farm-gate prices or disruption costs.
- The HS code field is intentionally blank because this table reports the mango commodity total rather than an extracted tariff-line record.

## Important classification caution

World Bank WITS HS-6 code 080450 covers **guavas, mangoes and mangosteens** together. Its country-level totals must not be labelled mango-only exports. See:
- 2024 combined HS-6 data: https://wits.worldbank.org/trade/comtrade/en/country/PAK/year/2024/tradeflow/Exports/partner/ALL/product/080450
- 2025 combined HS-6 data: https://wits.worldbank.org/trade/comtrade/en/country/PAK/year/2025/tradeflow/Exports/partner/ALL/product/080450

## Next data collection target

Obtain PBS 8-digit commodity-and-country rows for the mango tariff line and extract partner-level quantity/value. Cultivar-wise export statistics are not established by the national trade tables and must be sourced separately from a credible study or explicitly marked unavailable.
