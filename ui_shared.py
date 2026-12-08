"""Shared UI helpers; underlying mathematical model code is unchanged."""
import sys
from pathlib import Path
from dataclasses import asdict, replace
import streamlit as st
ROOT=Path(__file__).parent
SRC=ROOT/"src"
if str(SRC) not in sys.path: sys.path.insert(0,str(SRC))
from monte_carlo import SimulationConfig
from policy_comparison import compare_policies
from risk_metrics import calculate_risk_metrics

VARIETIES={
 "Sindhri":{
  "image":"https://thumb.wikimedia.org/wikipedia/commons/thumb/e/e9/Sindhri_Mango.JPG/960px-Sindhri_Mango.JPG",
  "summary":"Large, elongated mango with golden-yellow skin, juicy low-fibre flesh and a sweet, lightly tangy aroma.",
  "season":"Harvest: early June–late July",
  "origin":"Sindh, Pakistan",
  "taste":"Sweet with a slight tang; aromatic and juicy.",
  "features":"Large, elongated fruit; golden-yellow peel; medium-yellow pulp; relatively low fibre.",
  "harvest_window":"Early June to late July (published cultivar window; region and weather affect timing).",
  "export_window":"Usually June to early July in commercial availability guides; exports can vary by district, maturity and year.",
  "shelf_life":"About 10–14 days as an indicative cold-chain planning range, not a guaranteed cultivar-specific result.",
  "shelf_life_note":"Keep fruit carefully handled and under a suitable, uninterrupted mango cold chain. Ripeness, pulp temperature, disease and handling can shorten this estimate.",
  "credit":"Khalid Mahmood · CC BY-SA 3.0. Commons description identifies Sindhri; later structured data also tags Langra, so treat photo as illustrative.",
  "source":"https://commons.wikimedia.org/wiki/File:Sindhri_Mango.JPG"
 },
 "White Chaunsa":{
  "image":"https://thumb.wikimedia.org/wikipedia/commons/thumb/7/70/Chaunsa.JPG/960px-Chaunsa.JPG",
  "summary":"Late-season Chaunsa type with relatively thick skin, creamy pale pulp, rich sweetness and a strong fragrance.",
  "season":"Harvest: mid-August–mid-September",
  "origin":"Punjab, Pakistan",
  "taste":"Richly sweet, aromatic and creamy.",
  "features":"Medium-to-large fruit; relatively thick skin; pale or whitish-yellow pulp; valued for sweetness and late-season availability.",
  "harvest_window":"Mid-August to mid-September for Sufaid (White) Chaunsa in the published cultivar calendar.",
  "export_window":"Mainly August to September; some commercial availability calendars extend later depending on region and season.",
  "shelf_life":"About 12–16 days as an indicative cold-chain planning range, not a guaranteed cultivar-specific result.",
  "shelf_life_note":"A Pakistan government cluster report describes White Chaunsa as having thicker skin and better shelf life than SB Chaunsa. Actual duration still depends on maturity, treatment and temperature management.",
  "credit":"Jahanzaib Zai · CC BY-SA 3.0. Photo is labelled Chaunsa generally, not verified specifically as White Chaunsa.",
  "source":"https://commons.wikimedia.org/wiki/File:Chaunsa.JPG"
 },
 "Anwar Ratol":{
  "image":"https://thumb.wikimedia.org/wikipedia/commons/thumb/9/94/Anwar_Ratole.JPG/960px-Anwar_Ratole.JPG",
  "summary":"Relatively small mango prized for intense sweetness, a distinctive aroma and smooth, very low-fibre flesh.",
  "season":"Harvest: mid-June–late July",
  "origin":"Punjab, Pakistan",
  "taste":"Intensely sweet and strongly aromatic.",
  "features":"Small, smooth-skinned fruit; very low fibre, especially beneath the skin; valued for its concentrated flavour.",
  "harvest_window":"Mid-June to late July in the published cultivar calendar.",
  "export_window":"Generally June to early July in commercial availability guides; late lots and regional conditions can extend the window.",
  "shelf_life":"About 6–10 days as an indicative cold-chain planning range, not a guaranteed cultivar-specific result.",
  "shelf_life_note":"Treat this as a more time-sensitive variety in shipment planning. Firm maturity, gentle handling and prompt cooling are important; verify actual batch life with exporter or packhouse records.",
  "credit":"Khalid Mahmood · CC BY-SA 3.0.",
  "source":"https://commons.wikimedia.org/wiki/File:Anwar_Ratole.JPG"
 }
}

def get_config():
 inland=float(st.session_state.get("inland_days",2.0)); port=float(st.session_state.get("port_days",1.5)); sea=float(st.session_state.get("sea_days",4.5))
 return SimulationConfig(quantity_kg=float(st.session_state.get("quantity",10000.0)),initial_price_pkr_per_kg=float(st.session_state.get("selling_price",250.0)),variety=st.session_state.get("variety","Sindhri"),base_transit_days=inland+port+sea,inland_base_days=inland,port_base_days=port,sea_base_days=sea,delay_mean_days=float(st.session_state.get("delay_mean",2.0)),delay_std_days=float(st.session_state.get("delay_std",1.5)),ambient_temperature_c=float(st.session_state.get("temperature",28.0)),sea_temperature_c=float(st.session_state.get("sea_temperature",8.0)),annual_price_volatility=float(st.session_state.get("volatility",25))/100.0,jump_event_rate=float(st.session_state.get("jump_event_rate",0.04)),salvage_price_pkr_per_kg=float(st.session_state.get("salvage",20.0)),simulations=int(st.session_state.get("simulations",10000)),seed=int(st.session_state.get("seed",42)))

def config_signature(config): return tuple(sorted(asdict(config).items()))

def ensure_analysis(config=None):
 cfg=config or get_config(); signature=config_signature(cfg)
 if st.session_state.get("analysis_signature")!=signature:
  with st.spinner("Running Monte Carlo scenarios across operating policies..."): policy_df,results=compare_policies(cfg)
  st.session_state["analysis_signature"]=signature; st.session_state["analysis_policy_df"]=policy_df; st.session_state["analysis_results"]=results
 return st.session_state["analysis_policy_df"],st.session_state["analysis_results"]

def apply_theme():
    """Apply the shared mango-export visual system to every Streamlit page."""
    import plotly.express as px

    px.defaults.template = "plotly_white"
    px.defaults.color_discrete_sequence = ["#2f704d", "#e5b83e", "#d86b4b", "#7b9b83", "#8b7651"]

    st.markdown("""
    <style>
    :root {
      --mango-leaf: #174a35;
      --mango-green: #2f704d;
      --mango-gold: #e5b83e;
      --mango-paper: #fffaf0;
      --mango-muted: #687666;
      --mango-border: #e9dfca;
    }
    .stApp { background: #e8e9df; }
    .block-container { max-width: 1450px; padding-top: 1.5rem; padding-bottom: 3rem; }
    [data-testid="stSidebar"] { background: #f4ead6; border-right: 1px solid #e3d7bd; }
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 { color: var(--mango-leaf); }
    h1, h2, h3, h4, p, li, label { color: var(--mango-leaf); }
    h1 { font-family: Georgia, serif; font-weight: 700; letter-spacing: -.025em; }
    h2, h3 { letter-spacing: -.015em; }
    [data-testid="stMetric"] {
      background: var(--mango-paper); border: 1px solid var(--mango-border);
      border-radius: 17px; padding: 15px 18px; box-shadow: 0 5px 18px rgba(45,65,43,.045);
    }
    [data-testid="stMetricLabel"] { color: #7c806e; }
    [data-testid="stMetricValue"] { color: var(--mango-leaf); }
    [data-testid="stPlotlyChart"], [data-testid="stDataFrame"] {
      background: var(--mango-paper); border: 1px solid var(--mango-border);
      border-radius: 17px; padding: 9px; overflow: hidden;
    }
    div[data-testid="stAlert"] { border-radius: 14px; }
    .stButton > button, .stDownloadButton > button {
      border-radius: 12px; border: 1px solid #2f704d; font-weight: 700;
      transition: all .18s ease;
    }
    .stButton > button[kind="primary"] {
      background: linear-gradient(110deg, #174a35, #367451); color: white; border: 0;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
      border-color: #d3a82f; color: #174a35;
    }
    [data-testid="stExpander"] {
      background: rgba(255,250,240,.72); border: 1px solid var(--mango-border);
      border-radius: 14px;
    }
    .export-route {
      display: flex; align-items: center; justify-content: space-between; gap: 8px;
      background: linear-gradient(110deg,#f5e8cb,#fffaf0 58%,#e7e9d8);
      border: 1px solid #e7dbc1; border-radius: 18px; padding: 13px 17px;
      margin: 0 0 20px 0; color: var(--mango-leaf);
    }
    .route-stop { display:flex; align-items:center; gap:7px; font-size:.82rem; font-weight:750; }
    .route-icon { font-size:1.25rem; }
    .route-line { height:2px; flex:1; min-width:10px; background:#d9c99e; }
    .route-kicker { color:#8a7a4b; font-size:.65rem; text-transform:uppercase; letter-spacing:.12em; font-weight:800; }
    @media (max-width: 650px) {
      .export-route { flex-wrap:wrap; }
      .route-line { display:none; }
      .route-stop { width:46%; }
    }
    </style>
    <div class="export-route">
      <div><div class="route-kicker">Pakistan mango export route</div><div style="font-weight:800">Farm to international market</div></div>
      <div class="route-stop"><span class="route-icon">🌳</span> Orchard</div><div class="route-line"></div>
      <div class="route-stop"><span class="route-icon">📦</span> Packing</div><div class="route-line"></div>
      <div class="route-stop"><span class="route-icon">🚢</span> Karachi port</div><div class="route-line"></div>
      <div class="route-stop"><span class="route-icon">🌍</span> UAE buyer</div>
    </div>
    """, unsafe_allow_html=True)



def ensure_portfolio_analysis(config, quantities_by_variety):
    """Run the existing shipment model for each selected variety and combine shipment outcomes.

    The underlying mathematical models are unchanged. Each variety is simulated
    separately at its entered quantity; same seed/policy keeps scenario draws paired.
    """
    quantities = {name: float(quantities_by_variety.get(name, 0.0)) for name in VARIETIES}
    if any(value < 0 for value in quantities.values()):
        raise ValueError("Variety quantities cannot be negative.")
    active = {name: value for name, value in quantities.items() if value > 0}
    if not active:
        raise ValueError("Enter a positive harvest quantity for at least one mango variety.")
    signature = (config_signature(config), tuple(sorted(active.items())))
    if st.session_state.get("portfolio_analysis_signature") != signature:
        with st.spinner("Following all three mango varieties through the export journey..."):
            per_variety = {}
            for name, quantity in active.items():
                variety_config = replace(config, variety=name, quantity_kg=quantity)
                _, variety_results = compare_policies(variety_config)
                per_variety[name] = variety_results

            combined_results = {}
            for policy_name in per_variety[next(iter(per_variety))]:
                individual = [results[policy_name] for results in per_variety.values()]
                combined = dict(individual[0])
                for field in ("losses", "unsaleable_kg", "downgraded_kg", "saleable_kg"):
                    combined[field] = sum((result[field] for result in individual))
                combined["metrics"] = calculate_risk_metrics(combined["losses"])
                combined["variety_quantities_kg"] = dict(active)
                combined_results[policy_name] = combined

        st.session_state["portfolio_analysis_signature"] = signature
        st.session_state["portfolio_analysis_results"] = combined_results
        st.session_state["portfolio_variety_results"] = per_variety
    return st.session_state["portfolio_analysis_results"]
