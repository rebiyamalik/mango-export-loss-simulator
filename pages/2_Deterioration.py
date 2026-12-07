import sys
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ui_shared import apply_theme,get_config
from deterioration_model import sample_deterioration
st.set_page_config(page_title="Mango Deterioration Model",page_icon="🌡️",layout="wide")
apply_theme()
st.title("02 · Mango deterioration model")
st.caption("Cumulative temperature–time hazard across inland, port and sea stages.")
cfg=get_config()
st.latex(r"H=\sum_j s_v\left(0.012t_j+0.0018\max(T_j-10,0)t_j\right)")
st.latex(r"P(\text{quality event})=1-e^{-H}")
st.write("Longer exposure and higher temperatures increase cumulative severity. A variety sensitivity multiplier scales the illustrative hazard. The event is then allocated into unsaleable and downgraded shares.")
st.warning("The coefficients and variety multipliers are illustrative placeholders, not experimentally validated shelf-life kinetics. Air temperature is not the same as mango pulp temperature.")
temps=np.array([cfg.ambient_temperature_c,cfg.ambient_temperature_c,cfg.sea_temperature_c])
days=np.array([cfg.inland_base_days,cfg.port_base_days,cfg.sea_base_days])
_,_,prob=sample_deterioration(np.random.default_rng(cfg.seed),np.tile(days,(1,1)),temps.reshape(1,-1),cfg.variety)
a,b,c=st.columns(3);a.metric("Variety",cfg.variety);b.metric("Illustrative event probability",f"{prob[0]*100:.1f}%");c.metric("Total base exposure",f"{days.sum():.1f} days")
st.plotly_chart(px.bar(pd.DataFrame({"Stage":["Inland","Port","Sea"],"Duration (days)":days,"Assumed air temperature (°C)":temps}),x="Stage",y="Duration (days)",color="Assumed air temperature (°C)",title="Configured stage exposure"),use_container_width=True)
st.markdown("**Explain in presentation:** the model accumulates exposure at every route stage, rather than treating the whole journey as one temperature. The resulting probability is a model scenario, not an observed spoilage rate.")
