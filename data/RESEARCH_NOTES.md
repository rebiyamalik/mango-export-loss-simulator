# Research data notes

## National mango export totals

The first two rows in `data/export_statistics.csv` were transcribed from the Pakistan Bureau of Statistics' *Annual Analytical Report on Trade Statistics of Pakistan FY2023-24*, fruit export section (Table 24):

- FY2022-23: US$86 million; 108,622 metric tonnes.
- FY2023-24: US$117 million; 143,404 metric tonnes.

The report presents export value in whole USD millions and quantity in metric tonnes. The CSV converts metric tonnes to kilograms and the rounded value to whole USD for consistent numeric fields. Do not imply greater precision than the source provides.

Source PDF: https://www.pbos.gov.pk/wp-content/uploads/2020/07/Annual-Analytical-Report-on-Trade-Statistics-of-Pakistan-FY2023-24.pdf

## 2025-26 / 2026 mango season update

A further row records 78,000 metric tonnes and US$58.5 million for the 2026 mango export season, reported by Business Recorder on 18 November 2026 from the All Pakistan Fruit and Vegetable Exporters, Importers and Merchants Association (PFVA).

Source: https://www.brecorder.com/news/40449570/pakistans-mango-exports-decline-36-to-78000-tonnes-amid-middle-east-tensions?v=YsyNdR3w1-AR4k5z-sjxlQLX

**Evidence status:** this is an industry-association reported season figure, not a final audited PBS fiscal-year table. It is labelled "2025-26 (2026 mango season)" to distinguish the export season from a strictly July-June customs reporting period. The association also compared it with 123,000 tonnes and US$92.2 million in the previous season. Do not merge this observation with PBS annual rows as if the methodologies and periods were identical.

A separate APP report on 10 August 2026 recorded 44,882 tonnes only as a mid-season total up to 9 July; that partial figure is superseded for season-level context by the later 78,000-tonne report and must not be added to it.

## What this dataset does not establish

- These are national mango totals, not cultivar-wise figures.
- They do not provide a variety split for Sindhri, White Chaunsa or Anwar Ratol.
- They do not provide loss rates, farm-gate prices or disruption costs.
- The HS code field is intentionally blank where the source reports an aggregate mango commodity figure rather than an extracted tariff-line record.

## Important classification caution

World Bank WITS HS-6 code 080450 covers **guavas, mangoes and mangosteens** together. Its country-level totals must not be labelled mango-only exports. See:
- 2024 combined HS-6 data: https://wits.worldbank.org/trade/comtrade/en/country/PAK/year/2024/tradeflow/Exports/partner/ALL/product/080450
- 2025 combined HS-6 data: https://wits.worldbank.org/trade/comtrade/en/country/PAK/year/2025/tradeflow/Exports/partner/ALL/product/080450

## Next data collection target

Obtain PBS 8-digit commodity-and-country rows for the mango tariff line and extract partner-level quantity/value. Cultivar-wise export statistics are not established by the national trade tables and must be sourced separately from a credible study or explicitly marked unavailable.
