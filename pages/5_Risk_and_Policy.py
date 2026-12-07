import sys
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ui_shared import apply_theme,get_config,ensure_analysis
from sensitivity_analysis import run_sensitivity_analysis
st.set_page_config(page_title="Risk and Policy Analysis",page_icon="📊",layout="wide")
apply_theme()
st.title("05 · Risk and policy analysis")
st.caption("Monte Carlo aggregation, tail-risk measures, policy comparison and sensitivity.")
cfg=get_config()
policy_df,results=ensure_analysis(cfg)
selected=st.selectbox("Inspect policy",list(results))
r=results[selected]
a,b,c,d=st.columns(4);a.metric("Expected loss",f"PKR {r['metrics']['expected_loss_pkr']:,.0f}");b.metric("VaR 95%",f"PKR {r['metrics']['var_pkr']:,.0f}");c.metric("CVaR 95%",f"PKR {r['metrics']['cvar_pkr']:,.0f}");d.metric("Expected downgraded",f"{r['downgraded_kg'].mean():,.0f} kg")
st.plotly_chart(px.histogram(pd.DataFrame({"Loss (PKR)":r["losses"]}),x="Loss (PKR)",nbins=60,title=f"{selected}: simulated loss distribution"),use_container_width=True)
st.subheader("Policy comparison")
st.dataframe(policy_df.round(2),hide_index=True,use_container_width=True)
st.download_button("Download policy comparison CSV",policy_df.to_csv(index=False),"mango_policy_risk_comparison.csv","text/csv")
st.subheader("Sensitivity analysis")
st.caption("One-at-a-time low/base/high scenarios; this is not a confidence interval.")
with st.spinner("Evaluating sensitivity scenarios..."):
    sensitivity=run_sensitivity_analysis(cfg)
st.plotly_chart(px.bar(sensitivity,x="Maximum absolute change (PKR)",y="Parameter",orientation="h",title="Largest change in expected loss across tested assumptions"),use_container_width=True)
st.dataframe(sensitivity.round(2),hide_index=True,use_container_width=True)
st.download_button("Download sensitivity CSV",sensitivity.to_csv(index=False),"mango_sensitivity_analysis.csv","text/csv")
