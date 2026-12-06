import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))
from loss_calculator import calculate_loss

st.set_page_config(page_title="Mango Export Loss Simulator", page_icon="🥭", layout="wide")

st.title("🥭 Mango Export Supply Chain Disruption & Financial Loss Simulator")
st.caption("A transparent scenario-planning tool for Pakistani mango exports. Replace illustrative inputs with sourced data before using results as evidence.")

with st.expander("Trade-statistics classification safeguard", expanded=True):
    st.warning("Do not report HS-6 code 080450 as mango-only exports. It combines guavas, mangoes and mangosteens. Pakistan PCT codes distinguish mangoes (08045020), frozen mango (08045040) and mango pulp (08045050). Use the detailed PCT code and verify the tariff edition for the reporting year.")
    st.caption("The dashboard currently does not import or display national export totals. This safeguard prevents future trade-data integrations from silently treating the combined HS-6 group as mango exports.")

with st.sidebar:
    st.header("Shipment details")
    variety = st.selectbox("Mango variety", ["Sindhri", "White Chaunsa", "Anwar Ratol"])
    stage = st.selectbox("Disruption stage", ["Harvest / orchard", "Pre-cooling", "Packhouse", "Cold storage", "Inland transport", "Port / customs", "International transit"])
    disruption = st.selectbox("Disruption type", ["Temperature excursion", "Transport delay", "Packaging damage", "Handling damage", "Customs / documentation delay", "Other"])
    quantity = st.number_input("Shipment quantity (kg)", min_value=1.0, value=10000.0, step=500.0)
    selling_price = st.number_input("Expected selling price (PKR/kg)", min_value=0.0, value=250.0, step=5.0)
    loss_pct = st.slider("Quantity rendered unsaleable (%)", 0.0, 100.0, 10.0, 0.5)
    salvage_price = st.number_input("Recovery / salvage value (PKR per affected kg)", min_value=0.0, value=0.0, step=5.0)
    extra_cost = st.number_input("Additional disruption costs (PKR)", min_value=0.0, value=0.0, step=1000.0)
    baseline_cost = st.number_input("Original shipment cost (PKR, optional)", min_value=0.0, value=0.0, step=1000.0)

result = calculate_loss(quantity, selling_price, loss_pct, salvage_price, extra_cost)
affected = result["affected_quantity_kg"]
remaining = quantity - affected
baseline_revenue = quantity * selling_price
net_loss = result["total_loss_pkr"]

st.subheader(f"{variety} shipment — {disruption} at {stage}")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Estimated financial loss", f"PKR {net_loss:,.0f}")
c2.metric("Affected quantity", f"{affected:,.0f} kg")
c3.metric("Remaining saleable", f"{remaining:,.0f} kg")
c4.metric("Loss vs expected revenue", f"{(net_loss / baseline_revenue * 100 if baseline_revenue else 0):.1f}%")

st.info("This is a scenario estimate, not a verified market loss rate. The loss percentage, prices and extra costs are user inputs. Cite and date every value used in a research or commercial report.")

left, right = st.columns(2)
with left:
    st.markdown("#### Financial calculation")
    breakdown = pd.DataFrame({
        "Component": ["Value of affected mango", "Less: salvage recovery", "Additional disruption costs"],
        "PKR": [result["gross_product_loss_pkr"], -result["salvage_recovery_pkr"], result["additional_costs_pkr"]],
    })
    st.dataframe(breakdown, hide_index=True, use_container_width=True)
    st.metric("Net estimated loss", f"PKR {net_loss:,.0f}")
with right:
    st.markdown("#### Shipment quantity")
    quantity_data = pd.DataFrame({"Status": ["Affected", "Remaining saleable"], "Quantity (kg)": [affected, remaining]})
    fig = px.pie(quantity_data, names="Status", values="Quantity (kg)", hole=0.55)
    st.plotly_chart(fig, use_container_width=True)

st.divider()
st.subheader("Compare disruption scenarios")
st.write("Adjust the scenario rows below. These rows are blank examples until you enter your own assumptions.")
scenario_template = pd.DataFrame([
    {"Scenario": "Normal operation", "Loss rate (%)": 0.0, "Extra costs (PKR)": 0.0},
    {"Scenario": "Minor disruption", "Loss rate (%)": 5.0, "Extra costs (PKR)": 0.0},
    {"Scenario": "Major disruption", "Loss rate (%)": 15.0, "Extra costs (PKR)": 0.0},
])
edited = st.data_editor(scenario_template, hide_index=True, use_container_width=True, num_rows="dynamic")
scenario_rows = []
for _, row in edited.iterrows():
    calc = calculate_loss(quantity, selling_price, float(row["Loss rate (%)"]), salvage_price, float(row["Extra costs (PKR)"]))
    scenario_rows.append({"Scenario": row["Scenario"], "Estimated loss (PKR)": calc["total_loss_pkr"]})
scenario_df = pd.DataFrame(scenario_rows)
if not scenario_df.empty:
    st.plotly_chart(px.bar(scenario_df, x="Scenario", y="Estimated loss (PKR)", title="Estimated loss by scenario"), use_container_width=True)

st.download_button("Download current scenario (CSV)", data=pd.DataFrame([{
    "variety": variety, "stage": stage, "disruption": disruption,
    "shipment_quantity_kg": quantity, "selling_price_pkr_per_kg": selling_price,
    "affected_quantity_pct": loss_pct, "salvage_price_pkr_per_kg": salvage_price,
    "additional_costs_pkr": extra_cost, "estimated_loss_pkr": net_loss,
    "data_status": "USER-ENTERED SCENARIO; NOT VERIFIED INDUSTRY DATA",
}]).to_csv(index=False), file_name="mango_loss_scenario.csv", mime="text/csv")

st.caption("Method: affected quantity × expected selling price − salvage recovery + additional disruption costs. This simplified model does not yet include insurance, taxes, financing, contract penalties or quality discounts on the remaining fruit.")
