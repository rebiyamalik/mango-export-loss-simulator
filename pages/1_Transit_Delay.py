import sys
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ui_shared import apply_theme,get_config
from stochastic_delay import sample_delay_days
st.set_page_config(page_title="Transit Delay Model",page_icon="🚚",layout="wide")
apply_theme()
st.title("01 · Transit delay model")
st.caption("Gamma distribution — representing positive, right-skewed additional route delays.")
cfg=get_config()
st.latex(r" D \sim \operatorname{Gamma}(k,\theta),\quad k=(\mu/\sigma)^2,\quad \theta=\sigma^2/\mu")
st.write("The model matches the selected mean and standard deviation. Separate delay samples are allocated to inland, port and sea stages; their configured means add up to the route-wide mean.")
a,b,c=st.columns(3);a.metric("Mean delay",f"{cfg.delay_mean_days:.2f} days");b.metric("Std. deviation",f"{cfg.delay_std_days:.2f} days");c.metric("Base transit",f"{cfg.base_transit_days:.2f} days")
if cfg.delay_mean_days==0 or cfg.delay_std_days==0: st.info("With zero mean or zero standard deviation, the model returns a fixed delay rather than a random Gamma sample.")
else:
    sample=sample_delay_days(np.random.default_rng(cfg.seed),20000,cfg.delay_mean_days,cfg.delay_std_days)
    st.plotly_chart(px.histogram(pd.DataFrame({"Additional delay (days)":sample}),x="Additional delay (days)",nbins=60,title="Illustrative Gamma delay distribution"),use_container_width=True)
st.subheader("How to explain it")
st.markdown("- **Input:** expected delay and its variability.\n- **Distribution:** Gamma, because additional delay cannot be negative and may be right-skewed.\n- **Output:** a range of possible delay durations, not one fixed number.\n- **Limitation:** fit these parameters using observed route-level shipment records.")
