"""Shared UI helpers. This module does not change the mathematical models."""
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


VARIETIES = {
    "Sindhri": {
        "image": "https://alphonsomango.co.uk/cdn/shop/files/SindhriMangoesForSale-ProductPhoto.png?v=1750254951",
        "summary": "Large, elongated golden-yellow fruit with juicy, aromatic, relatively low-fibre flesh.",
        "season": "Early-season cultivar",
        "origin": "Sindh, Pakistan",
    },
    "White Chaunsa": {
        "image": "https://chaunsa.store/images/white-chaunsa.jpg",
        "summary": "Pale golden, oval fruit valued for its sweet, soft flesh and distinctive aroma.",
        "season": "Late-season cultivar",
        "origin": "Punjab / Pakistan",
    },
    "Anwar Ratol": {
        "image": "https://chaunsa.store/images/anwar-ratol.jpg",
        "summary": "Compact golden fruit, especially valued for intense sweetness, aroma and smooth flesh.",
        "season": "Seasonal cultivar",
        "origin": "Punjab / Pakistan",
    },
}


def get_config():
    """Build the existing SimulationConfig from persistent Streamlit widget state."""
    variety = st.session_state.get("variety", "Sindhri")
    quantity = float(st.session_state.get("quantity", 10000.0))
    price = float(st.session_state.get("selling_price", 250.0))
    inland = float(st.session_state.get("inland_days", 2.0))
    port = float(st.session_state.get("port_days", 1.5))
    sea = float(st.session_state.get("sea_days", 4.5))
    base = inland + port + sea
    return SimulationConfig(
        quantity_kg=quantity,
        initial_price_pkr_per_kg=price,
        variety=variety,
        base_transit_days=base,
        inland_base_days=inland,
        port_base_days=port,
        sea_base_days=sea,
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
    """Reuse the current session's result, recomputing only when inputs changed."""
    from streamlit.runtime.scriptrunner import get_script_run_ctx
    cfg = config or get_config()
    signature = config_signature(cfg)
    if st.session_state.get("analysis_signature") != signature:
        with st.spinner("Running Monte Carlo scenarios for all operating policies..."):
            policy_df, results = compare_policies(cfg)
        st.session_state["analysis_signature"] = signature
        st.session_state["analysis_policy_df"] = policy_df
        st.session_state["analysis_results"] = results
    return st.session_state["analysis_policy_df"], st.session_state["analysis_results"]


def apply_theme():
    st.markdown("""
    <style>
    :root { --mango-green:#245b43; --mango-gold:#d89a27; }
    .stApp { background: linear-gradient(180deg, rgba(239,246,239,.48), transparent 300px); }
    [data-testid="stSidebar"] { background: #f3f7f1; border-right: 1px solid #dce7dc; }
    [data-testid="stMetric"] { background: #ffffff; border: 1px solid #e2e9df; padding: 16px 18px; border-radius: 14px; }
    div[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 16px; }
    h1, h2, h3 { color: #214c39; }
    .hero { padding: 1.4rem 1.6rem; border-radius: 18px; background: linear-gradient(115deg,#194b38,#367451); color: white; margin-bottom: 1.2rem; }
    .hero h1 { color: white; margin: 0 0 .35rem 0; }
    .hero p { color: #e6f1e7; margin: 0; }
    .eyebrow { text-transform: uppercase; letter-spacing: .12em; font-size: .72rem; font-weight: 700; color: #e9c879; }
    .variety-note { color: #53665a; font-size: .9rem; min-height: 4.3rem; }
    </style>
    """, unsafe_allow_html=True)


def page_intro(title, subtitle):
    st.title(title)
    st.caption(subtitle)
