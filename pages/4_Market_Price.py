import sys
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ui_shared import apply_theme,get_config
from price_diffusion import simulate_market_price
st.set_page_config(page_title="Market Price Model",page_icon="📈",layout="wide")
apply_theme()
st.title("04 · Market price model")
st.caption("Geometric Brownian motion (GBM) — modelling uncertain market price at arrival.")
cfg=get_config()
st.latex(r"dS_t=\mu S_tdt+\sigma S_tdW_t")
st.latex(r"S_T=S_0\exp\left[(\mu-\frac{1}{2}\sigma^2)T+\sigma\sqrt{T}Z\right]")
st.write("GBM keeps simulated prices non-negative. Price volatility controls the spread of possible outcomes over the shipment's transit horizon.")
prices=simulate_market_price(np.random.default_rng(cfg.seed),cfg.initial_price_pkr_per_kg,cfg.base_transit_days+cfg.delay_mean_days,20000,0.0,cfg.annual_price_volatility)
a,b,c=st.columns(3);a.metric("Starting price",f"PKR {cfg.initial_price_pkr_per_kg:,.0f}/kg");b.metric("Annual volatility",f"{cfg.annual_price_volatility*100:.1f}%");c.metric("Simulated arrival median",f"PKR {np.median(prices):,.2f}/kg")
st.plotly_chart(px.histogram(pd.DataFrame({"Simulated arrival price (PKR/kg)":prices}),x="Simulated arrival price (PKR/kg)",nbins=60,title="GBM arrival-price distribution"),use_container_width=True)
st.warning("The current model uses zero annual drift by default and illustrative volatility. It does not yet model exchange-rate risk, export contract pricing or seasonal price jumps.")
