import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ui_shared import VARIETIES, apply_theme

st.set_page_config(
    page_title="Mango Varieties & Export Guide",
    page_icon="🥭",
    layout="wide",
)
apply_theme()

st.title("Mango Varieties & Export Guide")
st.caption(
    "Explore the characteristics, eating quality, harvest windows, export availability "
    "and indicative post-harvest life of Pakistan's three featured mango varieties."
)

st.info(
    "Season dates are reference windows, not fixed national dispatch dates. Harvest timing "
    "changes with district, weather, orchard management and year. Shelf-life figures are "
    "commercial planning estimates under suitable cold-chain handling, not guaranteed "
    "scientific results for every batch."
)

# Variety profiles
for name, details in VARIETIES.items():
    st.divider()
    image_col, info_col = st.columns([0.9, 1.6], gap="large")
    with image_col:
        st.image(details["image"], caption=f"{name} · {details['origin']}", use_container_width=True)
        st.caption(details["credit"])
    with info_col:
        st.subheader(name)
        st.write(details["summary"])
        a, b = st.columns(2)
        a.metric("Indicative shelf life", details["shelf_life"].split(" as an indicative")[0].replace("About ", ""))
        b.metric("Harvest window", details["season"].replace("Harvest: ", ""))
        st.markdown("**Taste and eating quality**")
        st.write(details["taste"])
        st.markdown("**Physical features**")
        st.write(details["features"])
        st.markdown("**Harvesting time**")
        st.write(details["harvest_window"])
        st.markdown("**Typical export availability**")
        st.write(details["export_window"])
        st.caption(details["shelf_life_note"])
        st.caption(f"Image source: {details['source']}")

st.divider()
st.subheader("Harvest and export calendar")
st.caption(
    "The cultivar windows below are drawn from a Pakistan mango supply-chain case study "
    and a Pakistan trade brochure. They describe typical availability, not a promise that "
    every district or exporter will have fruit throughout the full period."
)

calendar = pd.DataFrame([
    {
        "Variety": "Sindhri",
        "Harvest window": "Early June – late July",
        "Typical export availability": "June – early July",
        "Indicative shelf life (cold chain)": "10–14 days",
    },
    {
        "Variety": "Anwar Ratol",
        "Harvest window": "Mid-June – late July",
        "Typical export availability": "June – early July",
        "Indicative shelf life (cold chain)": "6–10 days",
    },
    {
        "Variety": "White Chaunsa",
        "Harvest window": "Mid-August – mid-September",
        "Typical export availability": "August – September",
        "Indicative shelf life (cold chain)": "12–16 days",
    },
])
st.dataframe(calendar, hide_index=True, use_container_width=True)

st.subheader("Pakistan's overall mango export season")
st.write(
    "Pakistan's export season generally starts in Sindh in the last week of May and continues "
    "through Punjab into September. Sindh's crop usually enters the market first; Punjab's "
    "later varieties extend the season."
)

st.subheader("What affects shelf life?")
st.markdown(
    "- **Harvest maturity:** fruit picked too immature or too ripe may not withstand the intended journey.\n"
    "- **Pulp temperature:** record fruit pulp temperature where possible; ambient air readings alone are not enough.\n"
    "- **Handling:** bruising, latex burns, poor de-sapping and rough loading can reduce marketable life.\n"
    "- **Packhouse practice:** sorting, hygienic washing, approved treatment where required, drying, grading and suitable packaging matter.\n"
    "- **Cold chain:** avoid temperature abuse and interruptions between packhouse, transport, port and destination."
)

st.warning(
    "Do not interpret the shelf-life estimates as validated values for your own shipments. "
    "For an academic or commercial prediction, replace them with packhouse trials or exporter "
    "records that identify cultivar, maturity stage, treatment, pulp temperature and days to "
    "market rejection."
)

st.markdown("### References and further reading")
st.markdown(
    "- [ACIAR / University of Agriculture Faisalabad – Pakistan mango supply-chain case study (2017–19)](https://research.aciar.gov.au/aik-saath/sites/_co-lab.aciar.gov.au.aik-saath/files/2020-09/Case%20study%20-%202017-19%20ACIAR%20Mango%20Agribusiness%20Research%20Program.pdf)\n"
    "- [Planning Commission of Pakistan / CABI – Mango Cluster Feasibility and Transformation Study (2020)](https://pc.gov.pk/uploads/report/Mango_Cluster_Report.pdf)\n"
    "- [Pakistan Trade Portal – Mango brochure and variety table](https://pakistantradeportal.gov.pk/storage/company_brochure/626089096e4af1650493705.pdf)"
)
st.caption(
    "Note: published sources provide harvest calendars and cultivar traits, but do not establish "
    "the exact shelf-life ranges shown above for all three varieties under one identical protocol. "
    "The shelf-life values are explicitly labelled as indicative planning estimates."
)
