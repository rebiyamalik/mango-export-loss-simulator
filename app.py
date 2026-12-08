import sys
from pathlib import Path
from dataclasses import replace

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ui_shared import VARIETIES, get_config, ensure_portfolio_analysis

st.set_page_config(
    page_title="Mango Export Supply Chain Disruption & Financial Loss Simulator",
    page_icon="🥭",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
:root { --leaf:#174a35; --leaf2:#2f704d; --paper:#fffaf0; --gold:#e7bb42; }
.stApp { background:#e8e9df; }
.block-container { max-width:1500px; padding-top:1.1rem; padding-bottom:2rem; }
[data-testid="stSidebar"] { background:#f4ead6; border-right:1px solid #e3d7bd; }
[data-testid="stMetric"] { background:#fffaf0; border:1px solid #e9dfca; border-radius:18px; padding:15px 17px; }
h1,h2,h3,h4,p,li { color:var(--leaf); }
.hero-panel { background:linear-gradient(115deg,#f5e8cb 0%,#f9f1df 58%,#e7e9d8 100%); border:1px solid #e7dbc1; border-radius:26px; padding:27px 30px; }
.eyebrow { text-transform:uppercase; letter-spacing:.15em; color:#8a7a4b; font-size:.72rem; font-weight:800; }
.hero-title { font-family:Georgia,serif; font-size:clamp(2rem,4vw,3.2rem); font-style:italic; line-height:1.08; color:#174a35; margin:.4rem 0 .6rem; }
.hero-copy { color:#687666; font-size:1rem; max-width:760px; margin-bottom:0; }
.panel { background:#fffaf0; border:1px solid #e9dfca; border-radius:20px; padding:18px 20px; height:100%; }
.mini-label { color:#8b927f; text-transform:uppercase; letter-spacing:.09em; font-size:.68rem; font-weight:700; }
.variety-card { background:#fffaf0; border:1px solid #e9dfca; border-radius:18px; padding:12px; height:100%; }
.mango-art { width:100%; height:145px; display:block; border-radius:12px; background:linear-gradient(135deg,#edf2df,#f8e8bd); }
.variety-card { overflow:hidden; }
.export-route { background:linear-gradient(115deg,#f8f0df,#eef2e4); border:1px solid #e7dbc1; border-radius:22px; padding:20px; }
.route-track { display:flex; align-items:center; justify-content:space-between; gap:8px; flex-wrap:wrap; }
.route-stop { flex:1 1 125px; text-align:center; padding:13px 8px; background:#fffaf0; border:1px solid #e8dfca; border-radius:15px; }
.route-stop .route-icon { font-size:1.7rem; }
.route-stop strong { display:block; color:#174a35; font-size:.88rem; margin-top:5px; }
.route-stop small { color:#899080; font-size:.72rem; }
.route-arrow { color:#b38b32; font-size:1.25rem; font-weight:800; }
.shipment-banner { margin-top:14px; padding:12px 15px; background:#174a35; color:#fffaf0; border-radius:13px; display:flex; justify-content:space-between; gap:12px; flex-wrap:wrap; font-size:.85rem; }
.variety-name { font-weight:800; color:#174a35; margin:.55rem 0 .15rem; }
.variety-desc { color:#687666; font-size:.84rem; min-height:3rem; }
.step-card { background:#fffaf0; border:1px solid #e9dfca; border-radius:16px; padding:14px 10px; text-align:center; min-height:112px; }
.step-icon { font-size:1.7rem; }
.step-name { color:#174a35; font-weight:750; font-size:.9rem; margin-top:.3rem; }
.step-note { color:#899080; font-size:.73rem; }
.loss-panel { background:linear-gradient(130deg,#f8edda,#fff8e9); border:1px solid #e8d9b9; border-radius:20px; padding:20px; height:100%; }
div[data-testid="stAlert"] { border-radius:14px; }
</style>
""", unsafe_allow_html=True)

def mango_illustration(name):
    """Self-contained SVG artwork: no external image host or redirect is required."""
    palettes = {
        "Sindhri": ("#f5c542", "#e99a25", "M 160 25 C 218 19 254 67 228 119 C 207 158 147 160 105 125 C 68 94 91 39 160 25 Z"),
        "White Chaunsa": ("#f4d45a", "#efad35", "M 160 22 C 207 18 242 58 231 103 C 220 148 170 157 124 137 C 81 119 78 70 110 39 C 123 27 141 22 160 22 Z"),
        "Anwar Ratol": ("#efc33d", "#e88d22", "M 160 28 C 204 21 230 58 220 101 C 210 143 177 151 145 140 C 104 127 91 91 106 57 C 117 33 137 27 160 28 Z"),
    }
    light, dark, shape = palettes.get(name, palettes["Sindhri"])
    return f\'''<svg class="mango-art" viewBox="0 0 320 170" role="img" aria-label="{name} mango illustration" xmlns="http://www.w3.org/2000/svg">
      <defs><linearGradient id="fruit-{name.replace(' ', '-')}" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{light}"/><stop offset="1" stop-color="{dark}"/></linearGradient></defs>
      <circle cx="48" cy="36" r="22" fill="#ffffff" opacity=".28"/><circle cx="276" cy="128" r="35" fill="#ffffff" opacity=".2"/>
      <path d="M160 29 Q163 13 179 8" fill="none" stroke="#79502c" stroke-width="7" stroke-linecap="round"/>
      <path d="M166 19 Q195 -3 221 12 Q198 34 166 19Z" fill="#39744a"/>
      <path d="{shape}" fill="url(#fruit-{name.replace(' ', '-')})" stroke="#d18a25" stroke-width="2"/>
      <path d="M123 53 Q105 82 124 111" fill="none" stroke="#fff7cf" stroke-width="9" stroke-linecap="round" opacity=".55"/>
      <path d="M178 43 Q210 55 211 84" fill="none" stroke="#fff2b3" stroke-width="4" stroke-linecap="round" opacity=".45"/>
      <path d="M0 151 Q80 136 160 151 T320 151 V170 H0Z" fill="#8da77a" opacity=".25"/>
      <text x="160" y="163" text-anchor="middle" font-size="9" fill="#55704f" font-family="Arial">PAKISTANI MANGO</text>
    </svg>\'''
    
# Business-friendly inputs. The advanced assumptions remain tucked away.
with st.sidebar:
    st.markdown("## 🥭 Mango Export")
    st.caption("Build your harvest shipment")
    st.markdown("**Harvest quantities by variety (kg)**")
    sindhri_kg = st.number_input("Sindhri", min_value=0.0, value=4000.0, step=250.0, key="sindhri_quantity")
    chaunsa_kg = st.number_input("White Chaunsa", min_value=0.0, value=3500.0, step=250.0, key="chaunsa_quantity")
    ratol_kg = st.number_input("Anwar Ratol", min_value=0.0, value=2500.0, step=250.0, key="ratol_quantity")
    quantities = {
        "Sindhri": sindhri_kg,
        "White Chaunsa": chaunsa_kg,
        "Anwar Ratol": ratol_kg,
    }
    total_quantity = sum(quantities.values())
    st.metric("Total harvest", f"{total_quantity:,.0f} kg")
    st.number_input("Expected selling price (PKR/kg)", min_value=1.0, value=250.0, step=5.0, key="selling_price")
    st.divider()
    st.markdown("**Export route**")
    st.caption("Pakistan → Karachi seaport → UAE market")
    st.number_input("Farm to Karachi (days)", min_value=0.0, value=2.0, step=0.5, key="inland_days")
    st.number_input("Time at Karachi port (days)", min_value=0.0, value=1.5, step=0.5, key="port_days")
    st.number_input("Sea journey to UAE (days)", min_value=0.0, value=4.5, step=0.5, key="sea_days")
    with st.expander("Additional shipment conditions"):
        st.number_input("Possible extra delay (average days)", min_value=0.0, value=2.0, step=0.5, key="delay_mean")
        st.number_input("Variation in extra delay (days)", min_value=0.0, value=1.5, step=0.5, key="delay_std")
        st.number_input("Farm / port temperature (°C)", min_value=0.0, value=28.0, step=1.0, key="temperature")
        st.number_input("Sea container temperature (°C)", min_value=0.0, value=8.0, step=1.0, key="sea_temperature")
        st.slider("Market price variation (%)", 0, 100, 25, key="volatility")
        st.slider("Chance of a shipment disruption", 0.0, 0.30, 0.04, 0.01, key="jump_event_rate")
        st.number_input("Value recovered from damaged mangoes (PKR/kg)", min_value=0.0, value=20.0, step=5.0, key="salvage")
        st.select_slider("Analysis detail", options=[1000, 5000, 10000, 25000, 50000], value=10000, key="simulations")
        st.number_input("Repeatable run number", min_value=0, value=42, step=1, key="seed")

cfg = replace(get_config(), quantity_kg=max(total_quantity, 1.0))

# Header and hero.
st.markdown("**🥭 PAKISTAN MANGO EXPORT · BUSINESS DASHBOARD**")
hero_left, hero_right = st.columns([2.4, 1])
with hero_left:
    st.markdown("""
    <div class="hero-panel">
      <div class="eyebrow">From Pakistan's orchards to the world</div>
      <div class="hero-title">Mango Export Supply Chain<br>Disruption &amp; Financial Loss Simulator</div>
      <p class="hero-copy">Harvest three famous Pakistani mango varieties, prepare the cargo, send it overseas — and discover how delays or poor conditions can affect the fruit and the exporter's business.</p>
    </div>
    """, unsafe_allow_html=True)
with hero_right:
    st.markdown(f"""
    <div class="panel">
      <div class="mini-label">Your export shipment</div>
      <div style="font-family:Georgia,serif;font-size:1.7rem;font-style:italic;color:#174a35;margin:.4rem 0">Three mango varieties</div>
      <div style="font-size:1.9rem;font-weight:800;color:#2f704d">{total_quantity:,.0f} kg</div>
      <div style="color:#899080;font-size:.82rem">Combined harvest quantity</div>
      <hr style="border:0;border-top:1px solid #e9dfca;margin:14px 0">
      <div style="color:#174a35;font-weight:700">Destination · UAE</div>
      <div style="color:#899080;font-size:.82rem">Via Karachi seaport</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")
st.markdown("### The mango harvest")
st.caption("Your shipment can contain all three varieties. Set a separate harvest quantity for each in the sidebar.")
variety_cols = st.columns(3)
for col, (name, details) in zip(variety_cols, VARIETIES.items()):
    with col:
        artwork = mango_illustration(name)
        st.markdown(
            f'<div class="variety-card">{artwork}<div class="variety-name">{name}</div><div class="variety-desc">{details["summary"]}</div><div class="mini-label">{details["season"]}</div></div>',
            unsafe_allow_html=True,
        )

st.write("")
st.markdown("### Follow the export journey")
st.caption("From harvest to the buyer's market.")
st.markdown("""
<div class="export-route">
  <div class="mini-label">The export route · Pakistan to the UAE</div>
  <div class="route-track">
    <div class="route-stop"><div class="route-icon">🌳</div><strong>Multan orchards</strong><small>Harvest &amp; collection</small></div>
    <div class="route-arrow">→</div>
    <div class="route-stop"><div class="route-icon">📦</div><strong>Packing house</strong><small>Sorting &amp; grading</small></div>
    <div class="route-arrow">→</div>
    <div class="route-stop"><div class="route-icon">❄️</div><strong>Cold chain</strong><small>Temperature care</small></div>
    <div class="route-arrow">→</div>
    <div class="route-stop"><div class="route-icon">🚢</div><strong>Karachi port</strong><small>Export shipment</small></div>
    <div class="route-arrow">→</div>
    <div class="route-stop"><div class="route-icon">🛒</div><strong>UAE market</strong><small>Buyer &amp; sale</small></div>
  </div>
  <div class="shipment-banner"><span>🥭 Fresh Pakistani mango cargo</span><strong>Farm → Port → International buyer</strong></div>
</div>
""", unsafe_allow_html=True)

st.write("")
st.markdown("### What happens to your shipment?")
st.caption("Start the journey to see how much of each variety reaches the buyer in good condition — and how much value the business may lose.")
if st.button("🥭 Start mango export journey", type="primary", use_container_width=True):
    st.session_state["journey_started"] = True
    st.session_state.pop("portfolio_analysis_signature", None)

if not st.session_state.get("journey_started", False):
    st.info("Set your harvest quantities and route details, then start the export journey to calculate the shipment outcome.")
    st.caption("The simulation will remain in the background. This home page shows business outcomes, not mathematical equations.")
    st.stop()

if total_quantity <= 0:
    st.error("Enter a positive harvest quantity for at least one mango variety.")
    st.stop()

try:
    results = ensure_portfolio_analysis(cfg, quantities)
except (ValueError, RuntimeError) as exc:
    st.error(f"Could not run this shipment: {exc}")
    st.stop()

baseline = results["Baseline"]
metrics = baseline["metrics"]
expected_saleable = float(baseline["saleable_kg"].mean())
expected_downgraded = float(baseline["downgraded_kg"].mean())
expected_unsaleable = float(baseline["unsaleable_kg"].mean())
expected_loss = float(metrics["expected_loss_pkr"])
dispatch_value = total_quantity * cfg.initial_price_pkr_per_kg

st.markdown("#### At the destination")
a, b, c = st.columns(3)
a.metric("Good-quality mangoes", f"{expected_saleable:,.0f} kg")
b.metric("Lower-grade mangoes", f"{expected_downgraded:,.0f} kg")
c.metric("Damaged / unsaleable mangoes", f"{expected_unsaleable:,.0f} kg")

left, right = st.columns([1.15, 1])
with left:
    st.markdown("**What arrived in the shipment**")
    quality = pd.DataFrame({
        "Shipment condition": ["Good quality", "Lower grade", "Damaged / unsaleable"],
        "Quantity (kg)": [expected_saleable, expected_downgraded, expected_unsaleable],
    })
    fig = px.pie(
        quality, names="Shipment condition", values="Quantity (kg)", hole=0.58,
        color="Shipment condition",
        color_discrete_map={"Good quality":"#3c8156", "Lower grade":"#e5b83e", "Damaged / unsaleable":"#d86b4b"},
    )
    fig.update_layout(margin=dict(t=12,b=8,l=0,r=0), legend_title_text="", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.markdown(f"""
    <div class="loss-panel">
      <div class="mini-label">The business owner's estimated loss</div>
      <div style="font-family:Georgia,serif;font-size:2.15rem;color:#b84f36;margin:.45rem 0">PKR {expected_loss:,.0f}</div>
      <div style="color:#687666">Estimated financial loss across all three varieties.</div>
      <hr style="border:0;border-top:1px solid #e8d9b9;margin:16px 0">
      <div style="color:#174a35;font-weight:700">Shipment value before export</div>
      <div style="font-size:1.2rem;color:#174a35">PKR {dispatch_value:,.0f}</div>
      <div style="color:#899080;font-size:.8rem;margin-top:12px">The estimate changes with your harvest quantities and journey conditions.</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")
st.markdown("### Variety-wise shipment summary")
variety_results = st.session_state.get("portfolio_variety_results", {})
variety_rows = []
for name, quantity in quantities.items():
    if quantity <= 0 or name not in variety_results:
        continue
    outcome = variety_results[name]["Baseline"]
    variety_rows.append({
        "Mango variety": name,
        "Harvested (kg)": quantity,
        "Good quality (kg)": float(outcome["saleable_kg"].mean()),
        "Downgraded (kg)": float(outcome["downgraded_kg"].mean()),
        "Damaged (kg)": float(outcome["unsaleable_kg"].mean()),
        "Estimated loss (PKR)": float(outcome["metrics"]["expected_loss_pkr"]),
    })
variety_summary = pd.DataFrame(variety_rows)
st.dataframe(
    variety_summary.style.format({
        "Harvested (kg)": "{:,.0f}",
        "Good quality (kg)": "{:,.0f}",
        "Downgraded (kg)": "{:,.0f}",
        "Damaged (kg)": "{:,.0f}",
        "Estimated loss (PKR)": "PKR {:,.0f}",
    }),
    hide_index=True,
    use_container_width=True,
)

st.markdown("### A simple business takeaway")
if expected_unsaleable > 0 or expected_downgraded > 0:
    st.warning(
        f"Some of the {total_quantity:,.0f} kg shipment may lose quality before reaching the buyer. "
        f"That means fewer full-price mangoes and an estimated loss of PKR {expected_loss:,.0f} for the exporter."
    )
else:
    st.success("In this scenario, the shipment is expected to arrive without downgraded or unsaleable fruit.")

st.caption("All quantities and financial outcomes are scenario estimates produced by the simulator, not records of an actual shipment. Each variety is simulated separately using the existing model; the displayed result combines their shipment outcomes.")
