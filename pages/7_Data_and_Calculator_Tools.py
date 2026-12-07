import sys
from pathlib import Path
import streamlit as st
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT)); sys.path.insert(0,str(ROOT/"src"))
from ui_shared import apply_theme,get_config
from loss_calculator import calculate_loss
from synthetic_data import generate_synthetic_dataset
st.set_page_config(page_title="Data and Calculator Tools",page_icon="🧰",layout="wide")
apply_theme()
st.title("07 · Data and calculator tools")
st.caption("Existing deterministic calculator, synthetic demonstration dataset and trade-code classification note.")
cfg=get_config()
st.subheader("Deterministic affected-quantity calculator")
st.caption("A simple single-scenario calculation, separate from the Monte Carlo distribution.")
loss_pct=st.slider("Quantity rendered unsaleable (%)",0.0,100.0,10.0,.5)
salvage=st.number_input("Recovery / salvage value (PKR per affected kg)",min_value=0.0,value=0.0,step=5.0)
extra=st.number_input("Additional disruption costs (PKR)",min_value=0.0,value=0.0,step=1000.0)
result=calculate_loss(cfg.quantity_kg,cfg.initial_price_pkr_per_kg,loss_pct,salvage,extra)
st.metric("Deterministic estimated loss",f"PKR {result['total_loss_pkr']:,.0f}")
st.json(result)
st.divider()
st.subheader("Synthetic demonstration dataset")
st.warning("Artificial records for software testing only. They are not exporter records, sensor observations, research measurements or empirical evidence.")
n=st.number_input("Number of synthetic shipments",min_value=1,max_value=10000,value=250,step=25)
seed=st.number_input("Synthetic data seed",min_value=0,value=42,step=1)
if st.button("Generate synthetic demonstration data"):
 shipments,temperatures=generate_synthetic_dataset(int(n),int(seed))
 st.success(f"Generated {len(shipments):,} synthetic shipments and {len(temperatures):,} synthetic temperature observations.")
 st.dataframe(shipments.head(10),hide_index=True,use_container_width=True)
 st.download_button("Download synthetic shipments CSV",shipments.to_csv(index=False),"synthetic_demo_shipments.csv","text/csv")
 st.download_button("Download synthetic temperature CSV",temperatures.to_csv(index=False),"synthetic_demo_temperature_observations.csv","text/csv")
st.divider()
st.subheader("Trade-statistics classification safeguard")
st.warning("Do not report HS-6 code 080450 as mango-only exports. It combines guavas, mangoes and mangosteens. Pakistan PCT codes distinguish mangoes (08045020), frozen mango (08045040) and mango pulp (08045050). Verify the tariff edition for the reporting year.")
