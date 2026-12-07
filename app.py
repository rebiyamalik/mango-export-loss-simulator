import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ui_shared import apply_theme, get_config, ensure_analysis, VARIETIES

st.set_page_config(
    page_title="Mango Export Supply Chain Disruption & Financial Loss Simulator",
    page_icon="🥭",
    layout="wide",
    initial_sidebar_state="expanded",
)
apply_theme()

# -------------------------------------------------------------------
# Shipment controls — the selected variety is the one simulated.
# -------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🥭 Export control room")
    st.caption("Configure one shipment scenario")
    st.selectbox("Shipment mango variety", list(VARIETIES), key="variety")
    st.number_input("Shipment quantity (kg)", min_value=100.0, value=10000.0, step=500.0, key="quantity")
    st.number_input("Expected market price (PKR/kg)", min_value=1.0, value=250.0, step=5.0, key="selling_price")

    st.divider()
    st.markdown("**Export route · days**")
    st.number_input("Farm to Karachi (inland)", min_value=0.0, value=2.0, step=0.5, key="inland_days")
    st.number_input("Karachi port dwell", min_value=0.0, value=1.5, step=0.5, key="port_days")
    st.number_input("Sea freight to UAE", min_value=0.0, value=4.5, step=0.5, key="sea_days")

    st.divider()
    st.markdown("**Disruption conditions**")
    st.number_input("Mean additional delay (days)", min_value=0.0, value=2.0, step=0.5, key="delay_mean")
    st.number_input("Delay standard deviation (days)", min_value=0.0, value=1.5, step=0.5, key="delay_std")
    st.number_input("Inland / port temperature (°C)", min_value=0.0, value=28.0, step=1.0, key="temperature")
    st.number_input("Sea reefer-air assumption (°C)", min_value=0.0, value=8.0, step=1.0, key="sea_temperature")
    st.slider("Annual price volatility (%)", 0, 100, 25, key="volatility")
    st.slider("Expected disruption events / shipment", 0.0, 0.30, 0.04, 0.01, key="jump_event_rate")
    st.number_input("Salvage value (PKR/affected kg)", min_value=0.0, value=20.0, step=5.0, key="salvage")
    st.select_slider("Monte Carlo runs", options=[1000, 5000, 10000, 25000, 50000], value=10000, key="simulations")
    st.number_input("Random seed", min_value=0, value=42, step=1, key="seed")

cfg = get_config()
selected_variety = VARIETIES[cfg.variety]

# -------------------------------------------------------------------
# Reference-inspired dashboard styling: warm orchard canvas,
# forest-green typography, rounded ivory panels and citrus accents.
# -------------------------------------------------------------------
st.markdown("""
<style>
:root { --leaf:#174a35; --leaf2:#2f704d; --cream:#f5ead3; --paper:#fffaf0; --gold:#e7bb42; --muted:#879184; }
.stApp { background:#e8e9df; }
.block-container { max-width:1500px; padding-top:1.25rem; padding-bottom:2rem; }
[data-testid="stSidebar"] { background:#f4ead6; border-right:1px solid #e3d7bd; }
[data-testid="stMetric"] { background:#fffaf0; border:1px solid #e9dfca; border-radius:18px; padding:15px 17px; }
h1,h2,h3,h4,p,li { color:var(--leaf); }
.hero-panel { background:linear-gradient(115deg,#f5e8cb 0%,#f9f1df 58%,#e7e9d8 100%); border:1px solid #e7dbc1; border-radius:26px; padding:28px 30px; }
.eyebrow { text-transform:uppercase; letter-spacing:.15em; color:#8a7a4b; font-size:.72rem; font-weight:800; }
.hero-title { font-family:Georgia,serif; font-size:clamp(2rem,4vw,3.3rem); font-style:italic; line-height:1.05; color:#174a35; margin:.4rem 0 .6rem; }
.hero-copy { color:#687666; font-size:1rem; max-width:720px; margin-bottom:0; }
.panel { background:#fffaf0; border:1px solid #e9dfca; border-radius:20px; padding:18px 20px; height:100%; }
.panel-title { color:#174a35; font-weight:750; font-size:1.05rem; margin-bottom:.3rem; }
.mini-label { color:#8b927f; text-transform:uppercase; letter-spacing:.09em; font-size:.68rem; font-weight:700; }
.variety-card { background:#fffaf0; border:1px solid #e9dfca; border-radius:18px; padding:12px; height:100%; }
.variety-card img { width:100%; height:138px; object-fit:cover; border-radius:12px; }
.variety-name { font-weight:800; color:#174a35; margin:.55rem 0 .15rem; }
.variety-desc { color:#687666; font-size:.84rem; min-height:3.1rem; }
.step-card { background:#fffaf0; border:1px solid #e9dfca; border-radius:16px; padding:14px 12px; text-align:center; min-height:112px; }
.step-icon { font-size:1.65rem; }
.step-name { color:#174a35; font-weight:750; font-size:.88rem; margin-top:.3rem; }
.step-note { color:#899080; font-size:.73rem; }
.loss-panel { background:linear-gradient(130deg,#f8edda,#fff8e9); border:1px solid #e8d9b9; border-radius:20px; padding:18px; }
div[data-testid="stAlert"] { border-radius:14px; }
</style>
""", unsafe_allow_html=True)

# Top navigation strip
nav1, nav2, nav3, nav4 = st.columns([3, 1, 1, 1])
with nav1:
    st.markdown("**🥭 MANGO EXPORT · RISK STUDIO**")
with nav2:
    st.caption("01 · Overview")
with nav3:
    st.caption("02 · Journey")
with nav4:
    st.caption("03 · Loss analysis")

# Hero area
hero_left, hero_right = st.columns([2.5, 1])
with hero_left:
    st.markdown(f"""
    <div class="hero-panel">
      <div class="eyebrow">Pakistan · Fresh mango export intelligence</div>
      <div class="hero-title">Mango Export Supply Chain<br>Disruption &amp; Financial Loss Simulator</div>
      <p class="hero-copy">Follow mangoes from the orchard to the overseas buyer. Explore how transit delays,
      temperature exposure and supply-chain disruptions can reduce fruit quality and the exporter's revenue.</p>
    </div>
    """, unsafe_allow_html=True)
with hero_right:
    st.markdown(f"""
    <div class="panel">
      <div class="mini-label">Current shipment setup</div>
      <div style="font-family:Georgia,serif;font-size:1.8rem;font-style:italic;color:#174a35;margin:.35rem 0">{cfg.variety}</div>
      <div style="font-size:1.8rem;font-weight:800;color:#2f704d">{cfg.quantity_kg:,.0f} kg</div>
      <div style="color:#899080;font-size:.82rem">Configured export quantity</div>
      <hr style="border:0;border-top:1px solid #e9dfca;margin:14px 0">
      <div style="color:#174a35;font-weight:700">Destination · UAE</div>
      <div style="color:#899080;font-size:.82rem">Karachi seaport → sea freight → importer</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")

# Variety cards: all three are shown as the export portfolio; selected one is simulated.
st.markdown("### Harvest portfolio")
st.caption("Three Pakistani mango varieties represented in the export workflow. The selected variety in the sidebar drives this simulation run.")
variety_cols = st.columns(3)
for col, (name, details) in zip(variety_cols, VARIETIES.items()):
    with col:
        image_html = ""
        if details.get("image"):
            st.markdown(f'<div class="variety-card"><img src="{details["image"]}" alt="{name} mango"><div class="variety-name">{name}</div><div class="variety-desc">{details["summary"]}</div><div class="mini-label">{details["season"]}</div></div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="variety-card"><div style="height:138px;background:#edf0df;border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:3rem">🥭</div><div class="variety-name">{name}</div><div class="variety-desc">{details["summary"]}</div><div class="mini-label">{details["season"]}</div></div>', unsafe_allow_html=True)
        if name == cfg.variety:
            st.success("Selected for this run")
        else:
            st.caption("Portfolio variety · not separately simulated")

st.write("")
st.markdown("### Orchard-to-export journey")
st.caption("A simplified view of the shipment route. The model estimates quality and financial exposure from the configured transit and disruption assumptions.")
journey = st.columns(5)
journey_items = [
    ("🌳", "Harvest", "Sindhri · Chaunsa · Anwar Ratol"),
    ("📦", "Packing", "Sorting and export preparation"),
    ("❄️", "Cold chain", "Temperature and handling exposure"),
    ("🚢", "Karachi port", "Port dwell and sea transit"),
    ("🌍", "UAE market", "Arrival quality and sale value"),
]
for col, (icon, title, note) in zip(journey, journey_items):
    with col:
        st.markdown(f'<div class="step-card"><div class="step-icon">{icon}</div><div class="step-name">{title}</div><div class="step-note">{note}</div></div>', unsafe_allow_html=True)

st.write("")
st.markdown("### Shipment risk dashboard")
st.caption("Results below are generated by the existing Monte Carlo and policy-comparison models using your sidebar inputs.")
if st.button("↻ Run / refresh shipment simulation", type="primary", use_container_width=True):
    st.session_state.pop("analysis_signature", None)
    st.rerun()

with st.spinner("Simulating shipment outcomes across operating policies..."):
    policy_df, results = ensure_analysis(cfg)

baseline = results["Baseline"]
metrics = baseline["metrics"]
total_value = cfg.quantity_kg * cfg.initial_price_pkr_per_kg
expected_loss = metrics["expected_loss_pkr"]
expected_unsaleable = float(baseline["unsaleable_kg"].mean())
expected_downgraded = float(baseline["downgraded_kg"].mean())
expected_saleable = float(baseline["saleable_kg"].mean())
loss_pct = (expected_loss / total_value * 100) if total_value else 0.0

k1, k2, k3, k4 = st.columns(4)
k1.metric("Expected financial loss", f"PKR {expected_loss:,.0f}", f"{loss_pct:.1f}% of dispatch value")
k2.metric("Expected saleable fruit", f"{expected_saleable:,.0f} kg")
k3.metric("Expected downgraded fruit", f"{expected_downgraded:,.0f} kg")
k4.metric("Expected unsaleable fruit", f"{expected_unsaleable:,.0f} kg")

left, right = st.columns([1.25, 1])
with left:
    st.markdown('<div class="panel-title">Where the shipment value is at risk</div>', unsafe_allow_html=True)
    quality = pd.DataFrame({
        "Outcome": ["Saleable", "Downgraded", "Unsaleable"],
        "Quantity (kg)": [expected_saleable, expected_downgraded, expected_unsaleable],
    })
    fig = px.pie(quality, names="Outcome", values="Quantity (kg)", hole=0.62,
                 color="Outcome", color_discrete_map={"Saleable":"#3c8156","Downgraded":"#e5b83e","Unsaleable":"#d86b4b"})
    fig.update_layout(margin=dict(t=15,b=10,l=5,r=5), legend_title_text="", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.markdown('<div class="loss-panel"><div class="mini-label">Exporter impact · model estimate</div>', unsafe_allow_html=True)
    st.markdown(f'<div style="font-family:Georgia,serif;font-size:2rem;color:#a84e35;margin:.35rem 0">PKR {expected_loss:,.0f}</div>', unsafe_allow_html=True)
    st.markdown(f'<div style="color:#687666">Expected loss against a configured dispatch value of PKR {total_value:,.0f}.</div>', unsafe_allow_html=True)
    st.markdown(f'<hr style="border:0;border-top:1px solid #e8d9b9;margin:14px 0"><div style="color:#174a35;font-weight:700">95% Value at Risk</div><div style="font-size:1.15rem;color:#174a35">PKR {metrics["var_pkr"]:,.0f}</div><div style="color:#174a35;font-weight:700;margin-top:10px">95% Conditional VaR</div><div style="font-size:1.15rem;color:#174a35">PKR {metrics["cvar_pkr"]:,.0f}</div></div>', unsafe_allow_html=True)

st.write("")
st.markdown("### Compare ways to protect the shipment")
policy_left, policy_right = st.columns([1.2, 1])
with policy_left:
    st.plotly_chart(
        px.bar(policy_df, x="Policy", y="Expected loss (PKR)", color="Policy",
               color_discrete_sequence=["#2f704d", "#e4b83e", "#d77b55", "#789a83"]),
        use_container_width=True,
    )
with policy_right:
    st.dataframe(policy_df.round(2), hide_index=True, use_container_width=True)
st.download_button("Download policy comparison CSV", policy_df.to_csv(index=False), "mango_policy_risk_comparison.csv", "text/csv")

st.info("Interpretation: the model represents deterioration and disruption as probabilistic shipment outcomes. It does not identify real individual mangoes as sick. Variety cards are a portfolio overview; only the variety selected in the sidebar is currently passed into the existing simulation model.")

st.warning("Research limitation: deterioration coefficients, variety sensitivity multipliers, policy costs, disruption severities and market assumptions are illustrative placeholders. They require calibration with real shipment-level evidence before empirical or commercial claims.")
