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
 "Sindhri":{"image":"https://thumb.wikimedia.org/wikipedia/commons/thumb/e/e9/Sindhri_Mango.JPG/960px-Sindhri_Mango.JPG","summary":"Large, elongated, golden-yellow mango known for sweet, juicy and aromatic flesh.","season":"Early-season cultivar","origin":"Sindh, Pakistan","credit":"Khalid Mahmood · CC BY-SA 3.0. Commons description identifies Sindhri; later structured data also tags Langra, so treat as illustrative.","source":"https://commons.wikimedia.org/wiki/File:Sindhri_Mango.JPG"},
 "White Chaunsa":{"image":"https://thumb.wikimedia.org/wikipedia/commons/thumb/7/70/Chaunsa.JPG/960px-Chaunsa.JPG","summary":"Late-season Chaunsa type valued for sweet, aromatic flesh and a soft texture.","season":"Late-season cultivar","origin":"Punjab, Pakistan","credit":"Jahanzaib Zai · CC BY-SA 3.0. Photo is labelled Chaunsa generally, not verified specifically as White Chaunsa.","source":"https://commons.wikimedia.org/wiki/File:Chaunsa.JPG"},
 "Anwar Ratol":{"image":"https://thumb.wikimedia.org/wikipedia/commons/thumb/9/94/Anwar_Ratole.JPG/960px-Anwar_Ratole.JPG","summary":"Smaller mango known for intense sweetness, strong aroma and smooth flesh.","season":"Seasonal cultivar","origin":"Punjab, Pakistan","credit":"Khalid Mahmood · CC BY-SA 3.0.","source":"https://commons.wikimedia.org/wiki/File:Anwar_Ratole.JPG"}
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
 st.markdown("""<style>
 .stApp{background:linear-gradient(180deg,rgba(239,246,239,.55),transparent 320px)}
 [data-testid="stSidebar"]{background:#f2f6f0;border-right:1px solid #dce7dc}
 [data-testid="stMetric"]{background:white;border:1px solid #e2e9df;padding:15px 17px;border-radius:14px}
 h1,h2,h3{color:#214c39}
 .hero{padding:1.5rem 1.7rem;border-radius:18px;background:linear-gradient(115deg,#194b38,#367451);color:white;margin-bottom:1rem}
 .hero h1{color:white;margin:0 0 .4rem 0}.hero p{color:#e6f1e7;margin:0}
 .eyebrow{text-transform:uppercase;letter-spacing:.12em;font-size:.72rem;font-weight:700;color:#f0d18a}
 </style>""",unsafe_allow_html=True)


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
