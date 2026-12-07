import sys
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
ROOT=Path(__file__).parent
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from ui_shared import apply_theme,get_config,ensure_analysis,VARIETIES
st.set_page_config(page_title="Mango Export Risk Simulator",page_icon="🥭",layout="wide")
apply_theme()
with st.sidebar:
 st.markdown("## 🥭 Export Risk Studio"); st.caption("Shipment assumptions")
 st.selectbox("Mango variety",list(VARIETIES),key="variety")
 st.number_input("Shipment quantity (kg)",min_value=100.0,value=10000.0,step=500.0,key="quantity")
 st.number_input("Expected market price (PKR/kg)",min_value=1.0,value=250.0,step=5.0,key="selling_price")
 st.divider(); st.markdown("**Route duration (days)**")
 st.number_input("Inland · Multan to Karachi",min_value=0.0,value=2.0,step=.5,key="inland_days")
 st.number_input("Karachi port dwell",min_value=0.0,value=1.5,step=.5,key="port_days")
 st.number_input("Sea · Karachi to UAE",min_value=0.0,value=4.5,step=.5,key="sea_days")
 st.divider(); st.markdown("**Risk assumptions**")
 st.number_input("Mean additional delay (days)",min_value=0.0,value=2.0,step=.5,key="delay_mean")
 st.number_input("Delay standard deviation (days)",min_value=0.0,value=1.5,step=.5,key="delay_std")
 st.number_input("Inland/port ambient temperature (°C)",min_value=0.0,value=28.0,step=1.0,key="temperature")
 st.number_input("Sea reefer-air assumption (°C)",min_value=0.0,value=8.0,step=1.0,key="sea_temperature")
 st.slider("Annual price volatility (%)",0,100,25,key="volatility")
 st.slider("Expected disruption events / shipment",0.0,.30,.04,.01,key="jump_event_rate")
 st.number_input("Salvage value (PKR/affected kg)",min_value=0.0,value=20.0,step=5.0,key="salvage")
 st.select_slider("Monte Carlo runs",options=[1000,5000,10000,25000,50000],value=10000,key="simulations")
 st.number_input("Random seed",min_value=0,value=42,step=1,key="seed")
cfg=get_config(); variety=VARIETIES[cfg.variety]
st.markdown('<div class="hero"><div class="eyebrow">Pakistan mango export analytics</div><h1>From orchard to export market</h1><p>Explore shipment risk, estimate potential financial exposure, and compare mitigation strategies.</p></div>',unsafe_allow_html=True)
st.info("Change shipment assumptions in the sidebar. Outputs are conditional scenario estimates, not guaranteed forecasts. The model pages explain the mathematics and limitations.")
st.subheader("Mango varieties")
cols=st.columns(3)
for col,(name,details) in zip(cols,VARIETIES.items()):
 with col:
  if details["image"]: st.image(details["image"],use_container_width=True)
  else: st.info("A verified cultivar-specific photo is not yet available for this card.")
  st.markdown("**"+name+"**"); st.write(details["summary"]); st.caption(details["season"]+" · "+details["origin"])
  st.caption(details["credit"])
  st.markdown("[Image/source details]("+details["source"]+")")
st.divider()
a,b=st.columns(2)
a.metric("Base route time",f"{cfg.base_transit_days:.1f} days")
b.metric("Shipment value at dispatch",f"PKR {cfg.quantity_kg*cfg.initial_price_pkr_per_kg:,.0f}")
if st.button("▶ Run / refresh risk analysis",type="primary",use_container_width=True):
 st.session_state.pop("analysis_signature",None); st.rerun()
with st.spinner("Preparing current shipment risk analysis..."): policy_df,results=ensure_analysis(cfg)
baseline=results["Baseline"]; m=baseline["metrics"]
st.subheader("Shipment risk snapshot")
a,b,c,d=st.columns(4)
a.metric("Expected financial loss",f"PKR {m['expected_loss_pkr']:,.0f}")
b.metric("95% Value at Risk",f"PKR {m['var_pkr']:,.0f}")
c.metric("95% Conditional VaR",f"PKR {m['cvar_pkr']:,.0f}")
d.metric("Expected unsaleable quantity",f"{baseline['unsaleable_kg'].mean():,.0f} kg")
st.caption("VaR is the 95th percentile of simulated losses. CVaR is the average of the worst 5% of simulated losses.")
left,right=st.columns(2)
with left:
 st.subheader("Financial loss by operating policy")
 st.plotly_chart(px.bar(policy_df,x="Policy",y="Expected loss (PKR)",color="Policy"),use_container_width=True)
with right:
 st.subheader("Expected product quality outcome")
 quality=pd.DataFrame({"Outcome":["Saleable","Downgraded","Unsaleable"],"Quantity (kg)":[baseline["saleable_kg"].mean(),baseline["downgraded_kg"].mean(),baseline["unsaleable_kg"].mean()]})
 st.plotly_chart(px.pie(quality,names="Outcome",values="Quantity (kg)",hole=.55),use_container_width=True)
st.subheader("Compare mitigation strategies")
st.dataframe(policy_df.round(2),hide_index=True,use_container_width=True)
st.download_button("Download policy comparison CSV",policy_df.to_csv(index=False),"mango_policy_risk_comparison.csv","text/csv")
st.warning("Research limitation: deterioration coefficients, variety sensitivity multipliers, policy costs, disruption severities and market assumptions are illustrative placeholders. They require calibration with real shipment-level evidence before empirical or commercial claims.")
