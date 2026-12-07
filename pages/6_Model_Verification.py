import sys
from pathlib import Path
import streamlit as st
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ui_shared import apply_theme,get_config
from model_verification import run_model_verification
st.set_page_config(page_title="Model Verification",page_icon="🧪",layout="wide")
apply_theme()
st.title("06 · Numerical model verification")
st.caption("Reproducible mathematical checks of implementation behaviour — not empirical validation.")
cfg=get_config()
st.info("These checks test whether selected simulation components behave consistently with their mathematical properties. Passing checks do not prove that illustrative parameters match real export shipments.")
n=st.select_slider("Verification sample size",options=[10000,25000,50000,100000,200000],value=50000)
if st.button("Run verification checks",type="primary"):
    result=run_model_verification(cfg,int(n))
    passed=int((result["Status"]=="PASS").sum())
    st.metric("Checks passed",f"{passed}/{len(result)}")
    st.dataframe(result,hide_index=True,use_container_width=True)
    st.download_button("Download verification report",result.to_csv(index=False),"mango_model_verification.csv","text/csv")
