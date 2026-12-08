import sys
import json
from pathlib import Path
from dataclasses import replace, asdict

import pandas as pd
import plotly.express as px
import streamlit as st
import streamlit.components.v1 as components

ROOT = Path(__file__).parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from ui_shared import get_config
from policy_comparison import compare_policies

@st.cache_data(show_spinner=False, max_entries=24)
def cached_policy_comparison(config_json):
    config_values = json.loads(config_json)
    config = replace(get_config(), **config_values)
    return compare_policies(config)

@st.cache_data(show_spinner=False, ttl=86400, max_entries=40)
def fetch_photo_bytes(url, local_path):
    """Load a fruit photograph from the local assets folder, downloading it once if absent."""
    import requests
    from PIL import Image
    from io import BytesIO
    from urllib.parse import urlparse, unquote

    destination = Path(local_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.is_file():
        try:
            with Image.open(destination) as image:
                image.load()
                return destination.read_bytes()
        except Exception:
            destination.unlink(missing_ok=True)

    headers = {"User-Agent": "PakistanFruitExportSimulator/1.0 (educational export dashboard)"}
    candidates = [url]
    parsed = urlparse(url)
    if parsed.netloc.lower().endswith("wikimedia.org") and "/Special:FilePath/" in parsed.path:
        filename = unquote(parsed.path.split("/Special:FilePath/", 1)[1])
        api = "https://commons.wikimedia.org/w/api.php"
        meta = requests.get(api, params={
            "action": "query", "format": "json", "titles": "File:" + filename,
            "prop": "imageinfo", "iiprop": "url", "iiurlwidth": 1200,
        }, headers=headers, timeout=20)
        meta.raise_for_status()
        pages = meta.json().get("query", {}).get("pages", {})
        for page in pages.values():
            info = (page.get("imageinfo") or [{}])[0]
            if info.get("thumburl"):
                candidates.insert(0, info["thumburl"])
            if info.get("url"):
                candidates.append(info["url"])

    last_error = None
    for candidate in dict.fromkeys(candidates):
        try:
            response = requests.get(candidate, timeout=25, headers=headers)
            response.raise_for_status()
            image = Image.open(BytesIO(response.content))
            image.load()
            output = BytesIO()
            image.convert("RGB").save(output, format="JPEG", quality=88, optimize=True)
            photo_bytes = output.getvalue()
            destination.write_bytes(photo_bytes)
            return photo_bytes
        except Exception as exc:
            last_error = exc
    raise RuntimeError("No valid photograph could be retrieved from the configured source.") from last_error

CATALOG_PATH = ROOT / "data" / "fruits_catalog.json"
with CATALOG_PATH.open("r", encoding="utf-8") as handle:
    FRUITS = json.load(handle)

st.set_page_config(
    page_title="Export Risk Simulator & Financial Analysis",
    page_icon="🍊",
    layout="wide",
    initial_sidebar_state="expanded",
)

LEAF = "#174a35"
GREEN = "#2f704d"
GOLD = "#e5b83e"
PAPER = "#fffaf0"
MUTED = "#687666"
SELLER_IMAGE = "https://upload.wikimedia.org/wikipedia/commons/e/e3/Pakistan_Orange_Seller.jpg"

st.markdown("""
<style>
:root { --leaf:#174a35; --green:#2f704d; --paper:#fffaf0; --gold:#e5b83e; --muted:#687666; }
.stApp, [data-testid="stAppViewContainer"] { background:#e8e9df; }
[data-testid="stHeader"] { background:#e8e9df; }
[data-testid="stToolbar"] { background:transparent; }
.block-container { max-width:1500px; padding-top:1.1rem; padding-bottom:2.6rem; }
[data-testid="stSidebar"] { background:#f4ead6; border-right:1px solid #e3d7bd; }
[data-testid="stMetric"] { background:#fffaf0; border:1px solid #e9dfca; border-radius:17px; padding:14px 16px; }
h1,h2,h3,h4,p,li,label { color:var(--leaf); }
.hero { background:linear-gradient(100deg,rgba(17,55,39,.92),rgba(28,77,52,.72)),url("https://upload.wikimedia.org/wikipedia/commons/e/e3/Pakistan_Orange_Seller.jpg"); background-size:cover; background-position:center 42%; border-radius:25px; padding:35px 36px; min-height:245px; display:flex; flex-direction:column; justify-content:center; box-shadow:0 12px 32px rgba(20,50,30,.12); }
.hero .eyebrow { color:#f0d58b; text-transform:uppercase; letter-spacing:.16em; font-size:.72rem; font-weight:800; }
.hero h1 { color:#fffaf0; font-family:Georgia,serif; font-size:clamp(2rem,4vw,3.25rem); line-height:1.08; margin:.55rem 0; max-width:850px; }
.hero p { color:#f5f0df; max-width:760px; font-size:1rem; margin:0; }
.panel { background:#fffaf0; border:1px solid #e9dfca; border-radius:18px; padding:17px 19px; height:100%; }
.fruit-card { background:#fffaf0; border:1px solid #e9dfca; border-radius:17px; padding:11px; height:100%; }
.fruit-card img { width:100%; height:155px; object-fit:cover; border-radius:12px; }
.fruit-name { color:#174a35; font-weight:800; font-size:1rem; margin:.55rem 0 .15rem; }
.fruit-copy { color:#687666; font-size:.82rem; line-height:1.48; min-height:0; margin:.3rem 0 .65rem; }
.pill { display:inline-block; background:#edf1e5; color:#2f704d; border-radius:99px; padding:4px 9px; font-size:.72rem; font-weight:750; }
.section-kicker { color:#8a7a4b; text-transform:uppercase; letter-spacing:.12em; font-size:.68rem; font-weight:800; }
div[data-testid="stAlert"] { border-radius:13px; }
.stButton>button { border-radius:11px; font-weight:750; }
.stButton>button[kind="primary"] { background:linear-gradient(110deg,#174a35,#367451) !important; color:#fffaf0 !important; border:1px solid #174a35 !important; opacity:1 !important; box-shadow:0 5px 14px rgba(23,74,53,.22); }
.stButton>button[kind="primary"] p, .stButton>button[kind="primary"] span { color:#fffaf0 !important; font-weight:800 !important; }
.stButton>button[kind="primary"]:hover { background:linear-gradient(110deg,#236344,#43865d) !important; color:#ffffff !important; border-color:#236344 !important; }
.stButton>button[kind="primary"]:focus { outline:3px solid rgba(229,184,62,.75) !important; outline-offset:2px; }
[data-testid="stTabs"] button { font-weight:750; }
@media(max-width:700px){ .hero{padding:24px 20px;min-height:220px;} }
</style>
""", unsafe_allow_html=True)

# Keep the fruit selection synchronized between the sidebar and Fruit Library.
def apply_fruit_defaults(name):
    record = FRUITS[name]
    st.session_state["selling_price"] = float(record["planning_export_price_pkr_kg"])
    st.session_state["purchase_price"] = float(record["planning_farm_price_pkr_kg"])
    st.session_state["cold_temp"] = float(record["planning_reefer_temp_c"])
    markets = record.get("export_destinations") or ["United Arab Emirates", "Afghanistan", "Kazakhstan", "United Kingdom", "China"]
    st.session_state["destination"] = markets[0]

def sync_fruit_from_sidebar():
    name = st.session_state.get("selected_fruit")
    if name in FRUITS:
        st.session_state["fruit_detail_select"] = name
        apply_fruit_defaults(name)

def sync_fruit_from_library():
    name = st.session_state.get("fruit_detail_select")
    if name in FRUITS:
        st.session_state["selected_fruit"] = name
        apply_fruit_defaults(name)

# Sidebar: business inputs only; model controls stay out of the public navigation.
def show_fruit_image(record, caption=None, compact=False):
    """Display a locally stored fruit photograph; fetch and save it only when first needed."""
    photo_url = str(record.get("photo_url") or "").strip()
    illustration_path = str(record.get("image") or "").strip()
    if not photo_url:
        st.info("No real photograph is configured for this fruit.")
        return
    try:
        # Keep the catalogue's SVG illustration separate; photographs are stored as JPG files.
        relative = Path(illustration_path)
        filename = relative.stem if relative.suffix.lower() == ".svg" else relative.stem
        local_photo = ROOT / "assets" / "fruits" / f"{filename}.jpg"
        photo = fetch_photo_bytes(photo_url, str(local_photo))
        st.image(photo, caption=caption, use_container_width=True)
    except Exception as exc:
        st.warning(f"Photograph could not be saved locally yet. Check the internet connection and photo source. ({type(exc).__name__})")

with st.sidebar:
    st.markdown("## 🍃 Export workspace")
    st.caption("Configure a shipment for any supported fruit")
    fruit_name = st.selectbox("Choose fruit for this shipment", list(FRUITS.keys()), key="selected_fruit", on_change=sync_fruit_from_sidebar)
    fruit = FRUITS[fruit_name]
    quantity = st.number_input("Harvest quantity (kg)", min_value=100.0, value=10000.0, step=500.0)
    selling_price = st.number_input("Expected export selling price (PKR/kg)", min_value=1.0, step=5.0, key="selling_price")
    purchase_price = st.number_input("Farm / procurement cost (PKR/kg)", min_value=0.0, step=5.0, key="purchase_price")
    packing_cost = st.number_input("Packing, handling & logistics budget (PKR)", min_value=0.0, value=150000.0, step=10000.0)
    fruit_markets = fruit.get("export_destinations") or ["United Arab Emirates", "Afghanistan", "Kazakhstan", "United Kingdom", "China"]
    if st.session_state.get("destination") not in fruit_markets:
        st.session_state["destination"] = fruit_markets[0]
    destination = st.selectbox("Destination market", fruit_markets, key="destination")
    if fruit.get("export_destinations"):
        st.caption("Destination choices are drawn from the selected fruit's recorded export markets.")
    else:
        st.caption("Fruit-specific destination records are unavailable for this item; showing Pakistan's leading overall fruit-export markets as planning choices.")
    st.divider()
    st.markdown("**Export route conditions**")
    inland_days = st.number_input("Farm to export port (days)", min_value=0.0, value=2.0, step=0.5)
    port_days = st.number_input("Port handling (days)", min_value=0.0, value=1.5, step=0.5)
    sea_days = st.number_input("Port to destination market (days)", min_value=0.0, value=4.5, step=0.5)
    with st.expander("Shipment condition assumptions"):
        ambient_temp = st.number_input("Road / port temperature (°C)", min_value=0.0, value=28.0, step=1.0)
        cold_temp = st.number_input("Reefer air temperature (°C)", min_value=0.0, step=1.0, key="cold_temp")
        delay_mean = st.number_input("Average additional delay (days)", min_value=0.0, value=2.0, step=0.5)
        delay_std = st.number_input("Delay variability (days)", min_value=0.0, value=1.5, step=0.5)
        disruption_rate = st.slider("Expected disruption events per shipment", 0.0, 0.30, 0.04, 0.01)
        analysis_runs = st.select_slider("Analysis detail", options=[1000, 5000, 10000, 25000], value=10000)
        run_seed = st.number_input("Repeatable scenario number", min_value=0, value=42, step=1)

total_days = inland_days + port_days + sea_days
current_signature = (fruit_name, quantity, selling_price, purchase_price, packing_cost, destination, inland_days, port_days, sea_days, ambient_temp, cold_temp, delay_mean, delay_std, disruption_rate, analysis_runs, run_seed)
cfg = replace(
    get_config(),
    quantity_kg=float(quantity),
    initial_price_pkr_per_kg=float(selling_price),
    variety=fruit_name,
    base_transit_days=float(total_days),
    inland_base_days=float(inland_days),
    port_base_days=float(port_days),
    sea_base_days=float(sea_days),
    ambient_temperature_c=float(ambient_temp),
    sea_temperature_c=float(cold_temp),
    delay_mean_days=float(delay_mean),
    delay_std_days=float(delay_std),
    jump_event_rate=float(disruption_rate),
    additional_cost_pkr=float(packing_cost),
    simulations=int(analysis_runs),
    seed=int(run_seed),
    salvage_price_pkr_per_kg=float(fruit["planning_salvage_pkr_kg"]),
)

st.markdown(
    '<div class="hero"><div class="eyebrow">Pakistan fruit exports · global trade</div>'
    '<h1>Export Risk Simulator &amp; Financial Analysis</h1>'
    '<p>Explore Pakistan’s major export fruits, plan a shipment, assess quality risks and understand the financial impact before cargo leaves the farm.</p></div>',
    unsafe_allow_html=True,
)
st.write("")

tab_dashboard, tab_fruits, tab_finance, tab_risk = st.tabs(["📊 Export Dashboard", "🍇 Fruit Library", "💰 Financial Analysis", "🧪 Risk Simulation"])

with tab_dashboard:
    st.markdown("### Shipment overview")
    st.caption("Change any sidebar assumption; shipment metrics and charts update automatically.")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Selected fruit", fruit_name)
    m2.metric("Shipment quantity", f"{quantity:,.0f} kg")
    m3.metric("Transit plan", f"{total_days:.1f} days")
    m4.metric("Destination", destination)
    left, right = st.columns([1.45, 1])
    with left:
        st.markdown(f"""
        <div class="panel">
          <div class="section-kicker">Fruit profile · {fruit["origin"]}</div>
          <h3 style="margin:.35rem 0">{fruit_name}</h3>
          <p style="color:#687666">{fruit["description"]}</p>
          <div><span class="pill">Harvest · {fruit["harvest_window"]}</span>
          <span class="pill">Shelf life · {fruit["shelf_life"]}</span></div>
          <p style="margin-top:12px;color:#687666"><b>Export qualities:</b> {fruit["features"]}</p>
        </div>
        """, unsafe_allow_html=True)
    with right:
        show_fruit_image(fruit, fruit.get("image_credit", "Illustrative fruit photograph"))
    st.write("")
    st.markdown("### Export journey")
    st.caption(f"{fruit_name} shipment from Pakistan to {destination}. Route mode and transit duration are indicative planning assumptions, not a live carrier schedule.")
    stages = st.columns(5)
    route_modes = {
        "Afghanistan": ("Road / land border", 3.0),
        "Kazakhstan": ("Road / multimodal", 8.0),
        "Kyrgyzstan": ("Road / multimodal", 9.0),
        "Uzbekistan": ("Road / multimodal", 8.0),
        "United Arab Emirates": ("Sea / air freight", 5.0),
        "Oman": ("Sea / air freight", 6.0),
        "Saudi Arabia": ("Sea / air freight", 7.0),
        "Qatar": ("Sea / air freight", 6.0),
        "Bahrain": ("Sea / air freight", 6.0),
        "United Kingdom": ("Sea / air freight", 18.0),
        "Germany": ("Sea / air freight", 20.0),
        "Netherlands": ("Sea / air freight", 20.0),
        "China": ("Sea / air freight", 14.0),
        "Malaysia": ("Sea / air freight", 12.0),
        "Indonesia": ("Sea / air freight", 13.0),
        "Bangladesh": ("Sea / air freight", 8.0),
        "Australia": ("Sea / air freight", 25.0),
        "Canada": ("Sea / air freight", 28.0),
        "Japan": ("Sea / air freight", 22.0),
        "Russia": ("Sea / air freight", 18.0),
        "Philippines": ("Sea / air freight", 15.0),
        "Turkey": ("Sea / air freight", 12.0),
        "France": ("Sea / air freight", 19.0),
        "Italy": ("Sea / air freight", 19.0),
        "Sri Lanka": ("Sea / air freight", 7.0),
        "Maldives": ("Sea / air freight", 8.0),
        "Azerbaijan": ("Road / multimodal", 6.0),
    }
    route_mode, indicative_transit = route_modes.get(destination, ("Sea / air freight", 10.0))
    buyer_market = f"{destination} · {route_mode}"
    handling_note = fruit.get("handling", "Inspect, grade, pack and protect the fruit during transit.")
    for col, (emoji, title, note) in zip(stages, [
        ("🌳", "Harvest", fruit["harvest_window"]),
        ("📦", "Grading & packing", handling_note),
        ("❄️", "Cold chain", f"Fruit-specific reefer set point: {cold_temp:g}°C"),
        ("🚚", "Export route", f"{route_mode} · approx. {indicative_transit:g} days to market"),
        ("🌍", "Buyer market", buyer_market),
    ]):
        with col:
            st.markdown(f'<div class="panel" style="text-align:center;padding:13px 8px"><div style="font-size:1.55rem">{emoji}</div><b>{title}</b><div style="font-size:.75rem;color:#687666">{note}</div></div>', unsafe_allow_html=True)
    st.write("")
    # Recalculate automatically after sidebar changes; cached configurations are instant.
    try:
        config_json = json.dumps(asdict(cfg), sort_keys=True)
        with st.spinner("Updating shipment analysis..."):
            policy_table, results = cached_policy_comparison(config_json)
        st.session_state["fruit_export_results"] = results
        st.session_state["fruit_export_policy_table"] = policy_table
        st.session_state["fruit_export_signature"] = current_signature
        st.session_state["fruit_export_name"] = fruit_name
    except Exception as exc:
        st.error(f"Could not calculate this shipment: {exc}")
    if st.session_state.get("fruit_export_signature") == current_signature and "fruit_export_results" in st.session_state:
        baseline = st.session_state["fruit_export_results"]["Baseline"]
        good = float(baseline["saleable_kg"].mean())
        downgraded = float(baseline["downgraded_kg"].mean())
        damaged = float(baseline["unsaleable_kg"].mean())
        loss = float(baseline["metrics"]["expected_loss_pkr"])
        packing_budget = float(packing_cost)
        packing_per_kg = packing_budget / quantity if quantity else 0.0
        quality_loss = float((baseline["losses"] - packing_budget - baseline["disruption_cost_pkr"]).clip(lower=0).mean())
        all_in_risk_cost = float(baseline["losses"].mean())
        a, b, c, d = st.columns(4)
        a.metric("Expected premium-grade arrival", f"{good:,.0f} kg")
        b.metric("Expected downgraded quantity", f"{downgraded:,.0f} kg")
        c.metric("Expected damaged quantity", f"{damaged:,.0f} kg")
        d.metric("Packing & logistics budget", f"PKR {packing_budget:,.0f}", f"PKR {packing_per_kg:,.2f} per kg")
        quality_chart_data = pd.DataFrame({"Arrival quality":["Premium / saleable","Downgraded","Damaged / unsaleable"],"Quantity (kg)":[good,downgraded,damaged]})
        quality_chart = px.pie(quality_chart_data, names="Arrival quality", values="Quantity (kg)", hole=.58,
                       color="Arrival quality",
                       color_discrete_map={"Premium / saleable":"#2f704d","Downgraded":"#e5b83e","Damaged / unsaleable":"#d86b4b"})
        quality_chart.update_layout(margin=dict(t=12,b=8,l=0,r=0), legend_title_text="", paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(quality_chart, use_container_width=True)
        st.markdown("#### Financial impact of this shipment")
        cost_frame = pd.DataFrame({
            "Cost component":["Fruit quality loss","Packing & logistics","Disruption events"],
            "Expected cost (PKR)":[quality_loss, packing_budget, float(baseline["disruption_cost_pkr"].mean())],
        })
        cost_chart = px.bar(cost_frame, x="Cost component", y="Expected cost (PKR)", color="Cost component",
                            color_discrete_sequence=["#d86b4b","#2f704d","#e5b83e"])
        cost_chart.update_layout(showlegend=False, margin=dict(t=15,b=10), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(cost_chart, use_container_width=True)
        st.metric("All-in expected risk impact", f"PKR {all_in_risk_cost:,.0f}",
                  help="Includes quality deterioration, packing/logistics budget, and stochastic disruption costs.")
        st.caption("Packaging and logistics are treated as a financial operating cost. Changing this budget changes the financial impact and profit, but does not directly change physical spoilage unless you also change protective packaging performance or handling assumptions.")
    else:
        st.info("Run the analysis to see expected arrival quality, risk impact and financial results. The model runs behind the scenes; this dashboard focuses on business outcomes.")

with tab_fruits:
    st.markdown("### Pakistan fruit export library")
    st.caption("Twenty fruit profiles from Pakistan’s production and export portfolio. Export rank varies by year and HS-code grouping; this is not a strict top-twenty export-value ranking.")
    fruit_items = list(FRUITS.items())
    for start in range(0, len(fruit_items), 4):
        cols = st.columns(4, gap="small")
        for col, (name, details) in zip(cols, fruit_items[start:start + 4]):
            with col:
                with st.container(border=True):
                    show_fruit_image(details, compact=True)
                    rank_text = f"Production rank #{details['production_rank_2025_26']}" if details.get("production_rank_2025_26") else "Production data not separately reported"
                    production_text = f"{details['production_000_tonnes_2025_26_provisional']:,} thousand tonnes (Jul–Mar)" if details.get("production_000_tonnes_2025_26_provisional") is not None else "FY26 production not separately reported"
                    st.markdown(f"**{rank_text} · {name}**")
                    st.caption(details["short_description"])
                    st.caption(production_text)
                    st.caption(f"Harvest · {details['harvest_window']} · Shelf life: {details['shelf_life']}")
    st.divider()
    detail_name = st.selectbox("Explore fruit details", list(FRUITS.keys()), key="fruit_detail_select", on_change=sync_fruit_from_library)
    detail = FRUITS[detail_name]
    d1, d2 = st.columns([1, 1.5])
    with d1:
        show_fruit_image(detail, detail.get("image_credit", "Illustrative fruit photograph"))
    with d2:
        st.markdown(f"## {detail_name}")
        st.write(detail["description"])
        if detail.get("production_000_tonnes_2025_26_provisional") is not None:
            st.markdown(f"**FY2025–26 provisional production:** {detail['production_000_tonnes_2025_26_provisional']:,} thousand tonnes (July–March)")
            st.markdown(f"**Production rank among separately reported fruits:** #{detail['production_rank_2025_26']}")
        else:
            st.info("A separate FY2025–26 production figure for this fruit was not available in the cited official table.")
        st.markdown(f"**Pakistan total fruit exports (national aggregate):** USD {detail['national_fruit_exports_fy26_usd_thousand']:,} thousand")
        st.caption(f"FY2025–26 fruit export quantity/value (provisional July–March): {detail['fruit_export_quantity_000_tonnes_2025_26_provisional']:,} thousand tonnes / PKR {detail['fruit_export_value_pkr_million_2025_26_provisional']:,} million. This is a national total, not this fruit's individual export figure.")
        st.caption("Production source: " + detail["production_period"] + ". Export source: " + detail["fruit_export_aggregate_source"] + ".")
        st.caption("Full-year national fruit export comparison: FY2025–26 USD " + str(detail["national_fruit_exports_fy26_usd_thousand"]) + " thousand vs FY2024–25 USD " + str(detail["national_fruit_exports_fy25_usd_thousand"]) + " thousand (" + str(detail["national_fruit_export_change_pct_fy26_vs_fy25"]) + "%).")
        st.markdown("**FY2025–26 export status:** " + str(detail.get("export_rank_label") or "No separate fruit-level export rank published"))
        st.caption(detail.get("export_rank_note", "No separately verified fruit-level export value is available."))
        st.markdown("**Pakistan export destinations:** " + ", ".join(detail["export_destinations"]))
        st.caption(f"Destination data: {detail['destination_data_year']} · {detail['destination_data_source']}")
        st.markdown(f"**Main growing regions:** {detail['origin']}")
        st.markdown(f"**Key features:** {detail['features']}")
        st.markdown(f"**Harvesting season:** {detail['harvest_window']}")
        st.markdown(f"**Indicative shelf life:** {detail['shelf_life']}")
        st.markdown(f"**Export / marketing window:** {detail['export_window']}")
        st.markdown(f"**Handling note:** {detail['handling']}")
    st.caption("Shelf-life ranges are indicative planning guides. Actual life depends on cultivar, maturity, post-harvest treatment, temperature, humidity and handling. Confirm with a packhouse or destination-market protocol.")

with tab_finance:
    st.markdown("### Export financial analysis")
    st.caption("Financial results combine the shipment-quality simulation with the business costs entered in the sidebar.")
    if st.session_state.get("fruit_export_name") != fruit_name or st.session_state.get("fruit_export_signature") != current_signature or "fruit_export_results" not in st.session_state:
        st.info("Run an export risk analysis on the Export Dashboard first. Then return here for the financial breakdown.")
    else:
        baseline = st.session_state["fruit_export_results"]["Baseline"]
        saleable = float(baseline["saleable_kg"].mean())
        downgraded = float(baseline["downgraded_kg"].mean())
        unsaleable = float(baseline["unsaleable_kg"].mean())
        expected_revenue = saleable * selling_price + downgraded * selling_price * 0.65 + unsaleable * cfg.salvage_price_pkr_per_kg
        procurement = quantity * purchase_price
        disruption_cost = float(baseline.get("disruption_cost_pkr", pd.Series([0.0])).mean())
        total_cost = procurement + packing_cost + disruption_cost
        net_profit = expected_revenue - total_cost
        gross_sales = quantity * selling_price
        risk_loss = float(baseline["metrics"]["expected_loss_pkr"])
        f1, f2, f3, f4 = st.columns(4)
        f1.metric("Estimated sales revenue", f"PKR {expected_revenue:,.0f}")
        f2.metric("Total operating + purchase cost", f"PKR {total_cost:,.0f}")
        f3.metric("Estimated net profit / loss", f"PKR {net_profit:,.0f}")
        f4.metric("Profit margin", f"{(net_profit / expected_revenue * 100):.1f}%" if expected_revenue else "—")
        finance_frame = pd.DataFrame({
            "Financial item":["Expected sales revenue","Fruit procurement","Packing & logistics","Expected disruption cost","Estimated net profit / loss"],
            "PKR":[expected_revenue,-procurement,-packing_cost,-disruption_cost,net_profit]
        })
        fig = px.bar(finance_frame, x="Financial item", y="PKR", color="Financial item",
                     color_discrete_sequence=["#2f704d","#e5b83e","#d86b4b","#7b9b83"])
        fig.update_layout(showlegend=False, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(t=15,b=10))
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("#### Shipment value at destination")
        st.dataframe(pd.DataFrame([
            {"Quality grade":"Premium / saleable","Expected quantity (kg)":saleable,"Expected unit price (PKR/kg)":selling_price,"Revenue (PKR)":saleable*selling_price},
            {"Quality grade":"Downgraded","Expected quantity (kg)":downgraded,"Expected unit price (PKR/kg)":selling_price*.65,"Revenue (PKR)":downgraded*selling_price*.65},
            {"Quality grade":"Damaged / salvage","Expected quantity (kg)":unsaleable,"Expected unit price (PKR/kg)":cfg.salvage_price_pkr_per_kg,"Revenue (PKR)":unsaleable*cfg.salvage_price_pkr_per_kg},
        ]).style.format({"Expected quantity (kg)":"{:,.0f}","Expected unit price (PKR/kg)":"{:,.0f}","Revenue (PKR)":"PKR {:,.0f}"}), hide_index=True, use_container_width=True)
        st.caption(f"Gross full-quality shipment value before losses: PKR {gross_sales:,.0f}. Modelled risk impact (including configured disruption and packing/logistics assumptions): PKR {risk_loss:,.0f}. Net profit above is a simplified planning estimate and excludes taxes, commissions, financing, insurance and any costs not entered.")
        if net_profit < 0:
            st.error("Under the current assumptions, this shipment is projected to make a loss. Review selling price, procurement cost, transit time and handling budget.")
        else:
            st.success("Under the current assumptions, this shipment is projected to generate a positive operating margin.")

with tab_risk:
    st.markdown("### Shipment risk and operating strategy comparison")
    st.caption("The Monte Carlo engine evaluates thousands of possible shipment outcomes for the selected fruit. Compare practical business strategies without needing to interpret the mathematics.")
    if st.session_state.get("fruit_export_signature") != current_signature or "fruit_export_policy_table" not in st.session_state:
        st.info("Run the export risk analysis first. Results will compare baseline operations with faster transport, improved cold chain, backup logistics and a combined strategy.")
    else:
        policy_table = st.session_state["fruit_export_policy_table"].copy()
        best_row = policy_table.sort_values("Expected loss (PKR)").iloc[0]
        r1, r2, r3 = st.columns(3)
        r1.metric("Lowest expected loss strategy", str(best_row["Policy"]))
        r2.metric("Expected loss", f"PKR {best_row['Expected loss (PKR)']:,.0f}")
        r3.metric("Net savings vs baseline", f"PKR {best_row['Net savings vs baseline (PKR)']:,.0f}")
        risk_chart = px.bar(policy_table, x="Policy", y="Expected loss (PKR)", color="Policy",
                            title="Expected financial loss by export strategy",
                            color_discrete_sequence=["#2f704d","#e5b83e","#d86b4b","#7b9b83","#8b7651"])
        risk_chart.update_layout(showlegend=False, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(t=45,b=10))
        st.plotly_chart(risk_chart, use_container_width=True)
        st.markdown("#### Strategy performance")
        st.dataframe(policy_table.style.format({
            "Expected loss (PKR)":"PKR {:,.0f}", "VaR 95% (PKR)":"PKR {:,.0f}",
            "CVaR 95% (PKR)":"PKR {:,.0f}", "Spoilage probability (%)":"{:.1f}%",
            "Expected unsaleable (kg)":"{:,.0f}", "Expected downgrade (kg)":"{:,.0f}",
            "Policy cost (PKR)":"PKR {:,.0f}", "Avoided spoilage vs baseline (kg)":"{:,.0f}",
            "Net savings vs baseline (PKR)":"PKR {:,.0f}"
        }), hide_index=True, use_container_width=True)
        st.caption(f"Simulation runs: {analysis_runs:,}. Outputs are scenario estimates, not observed shipment outcomes.")

st.write("")
st.markdown("---")
st.caption("Hero photograph: ‘Pakistan Orange Seller’, Steve Evans, CC BY 2.0, via Wikimedia Commons. Data integrity: national export figures are reported by official sources at HS-category level, not for every individual fruit. The simulator’s loss rates and financial outputs are scenario estimates, not measured exporter records. Fruit-specific planning prices are editable assumptions, not official market quotations.")
st.markdown("**Sources:** [Pakistan Economic Survey 2024–25](https://finance.gov.pk/survey/chapter_25/2_Agriculture.pdf) · [TDAP Fruit Export Brochure](https://agro.tdap.gov.pk/wp-content/uploads/2025/11/Brochure-fruit.pdf) · [Ministry of National Food Security fruit statistics](https://mnfsr.gov.pk/SiteImage/Misc/files/Fruit%20Vegetable%20and%20Condiments%20Statistics%2023-24.pdf)")
