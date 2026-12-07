import sys
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ui_shared import apply_theme,get_config
from disruption_jumps import sample_disruption_jumps
st.set_page_config(page_title="Disruption Model",page_icon="⚠️",layout="wide")
apply_theme()
st.title("03 · Supply-chain disruption model")
st.caption("Compound Poisson process — allowing zero, one or multiple disruption events per shipment.")
cfg=get_config()
st.latex(r"N\sim\operatorname{Poisson}(\lambda),\quad E[N]=\lambda")
st.latex(r"J_T=\sum_{i=1}^{N}X_i,\qquad J_C=\sum_{i=1}^{N}C_i")
st.write("The Poisson variable counts events per shipment. Each event contributes a random delay and additional cost. This differs from a simple yes/no disruption flag because multiple events can occur.")
events,days,cost=sample_disruption_jumps(np.random.default_rng(cfg.seed),20000,cfg.jump_event_rate,3.0,15000.0)
a,b,c=st.columns(3);a.metric("Expected events / shipment",f"{cfg.jump_event_rate:.2f}");b.metric("Simulated event occurrence",f"{(events>0).mean()*100:.1f}%");c.metric("Mean extra cost",f"PKR {cost.mean():,.0f}")
st.plotly_chart(px.histogram(pd.DataFrame({"Disruption events":events}),x="Disruption events",nbins=max(2,int(events.max())+1),title="Poisson event-count distribution"),use_container_width=True)
st.caption("The event intensity and event severity values are assumptions. Historical port, weather, transport and handling incident records are needed to calibrate them.")
