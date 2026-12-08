"""Shared helpers and visual theme for the multi-fruit export platform."""
import sys
from pathlib import Path
from dataclasses import asdict
import streamlit as st

ROOT = Path(__file__).parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from monte_carlo import SimulationConfig
from policy_comparison import compare_policies


def get_config():
    inland = float(st.session_state.get("inland_days", 2.0))
    port = float(st.session_state.get("port_days", 1.5))
    sea = float(st.session_state.get("sea_days", 4.5))
    return SimulationConfig(
        quantity_kg=float(st.session_state.get("quantity", 10000.0)),
        initial_price_pkr_per_kg=float(st.session_state.get("selling_price", 250.0)),
        variety=st.session_state.get("variety", "Kinnow / Citrus"),
        base_transit_days=inland + port + sea,
        inland_base_days=inland, port_base_days=port, sea_base_days=sea,
        delay_mean_days=float(st.session_state.get("delay_mean", 2.0)),
        delay_std_days=float(st.session_state.get("delay_std", 1.5)),
        ambient_temperature_c=float(st.session_state.get("temperature", 28.0)),
        sea_temperature_c=float(st.session_state.get("sea_temperature", 8.0)),
        annual_price_volatility=float(st.session_state.get("volatility", 25)) / 100.0,
        jump_event_rate=float(st.session_state.get("jump_event_rate", 0.04)),
        salvage_price_pkr_per_kg=float(st.session_state.get("salvage", 20.0)),
        simulations=int(st.session_state.get("simulations", 10000)),
        seed=int(st.session_state.get("seed", 42)),
    )


def config_signature(config):
    return tuple(sorted(asdict(config).items()))


def ensure_analysis(config=None):
    cfg = config or get_config()
    signature = config_signature(cfg)
    if st.session_state.get("analysis_signature") != signature:
        with st.spinner("Running Monte Carlo shipment scenarios across export strategies..."):
            policy_df, results = compare_policies(cfg)
        st.session_state["analysis_signature"] = signature
        st.session_state["analysis_policy_df"] = policy_df
        st.session_state["analysis_results"] = results
    return st.session_state["analysis_policy_df"], st.session_state["analysis_results"]


def apply_theme():
    """Apply the shared visual system used throughout the fruit export platform."""
    import plotly.express as px
    px.defaults.template = "plotly_white"
    px.defaults.color_discrete_sequence = ["#2f704d", "#e5b83e", "#d86b4b", "#7b9b83", "#8b7651"]
    st.markdown("""
    <style>
    :root { --leaf:#174a35; --green:#2f704d; --gold:#e5b83e; --paper:#fffaf0; --muted:#687666; --border:#e9dfca; }
    .stApp { background:#e8e9df; }
    .block-container { max-width:1450px; padding-top:1.5rem; padding-bottom:3rem; }
    [data-testid="stSidebar"] { background:#f4ead6; border-right:1px solid #e3d7bd; }
    [data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,[data-testid="stSidebar"] h3,h1,h2,h3,h4,p,li,label { color:var(--leaf); }
    h1 { font-family:Georgia,serif; font-weight:700; letter-spacing:-.025em; }
    [data-testid="stMetric"] { background:var(--paper); border:1px solid var(--border); border-radius:17px; padding:15px 18px; }
    [data-testid="stMetricLabel"] { color:#7c806e; } [data-testid="stMetricValue"] { color:var(--leaf); }
    [data-testid="stPlotlyChart"],[data-testid="stDataFrame"] { background:var(--paper); border:1px solid var(--border); border-radius:17px; padding:9px; }
    div[data-testid="stAlert"] { border-radius:14px; }
    .stButton>button,.stDownloadButton>button { border-radius:12px; border:1px solid var(--green); font-weight:700; }
    .stButton>button[kind="primary"] { background:linear-gradient(110deg,#174a35,#367451); color:white; border:0; }
    [data-testid="stExpander"] { background:rgba(255,250,240,.72); border:1px solid var(--border); border-radius:14px; }
    .export-route { display:flex; align-items:center; justify-content:space-between; gap:8px; background:linear-gradient(110deg,#f5e8cb,#fffaf0 58%,#e7e9d8); border:1px solid #e7dbc1; border-radius:18px; padding:13px 17px; margin:0 0 20px 0; color:var(--leaf); }
    .route-stop { display:flex; align-items:center; gap:7px; font-size:.82rem; font-weight:750; } .route-icon { font-size:1.25rem; }
    .route-line { height:2px; flex:1; min-width:10px; background:#d9c99e; } .route-kicker { color:#8a7a4b; font-size:.65rem; text-transform:uppercase; letter-spacing:.12em; font-weight:800; }
    @media(max-width:650px){.export-route{flex-wrap:wrap}.route-line{display:none}.route-stop{width:46%}}
    </style>
    <div class="export-route">
      <div><div class="route-kicker">Pakistan fruit export network</div><div style="font-weight:800">Farm to international market</div></div>
      <div class="route-stop"><span class="route-icon">🌳</span> Farm</div><div class="route-line"></div>
      <div class="route-stop"><span class="route-icon">📦</span> Packing</div><div class="route-line"></div>
      <div class="route-stop"><span class="route-icon">🚢</span> Export port</div><div class="route-line"></div>
      <div class="route-stop"><span class="route-icon">🌍</span> Buyer market</div>
    </div>
    """, unsafe_allow_html=True)
