import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))
from loss_calculator import calculate_loss
from monte_carlo import SimulationConfig, STAGE_NAMES
from policy_comparison import compare_policies
from sensitivity_analysis import run_sensitivity_analysis
from model_verification import run_model_verification
from synthetic_data import generate_synthetic_dataset

st.set_page_config(page_title="Mango Export Loss Simulator", page_icon="🥭", layout="wide")
st.title("🥭 Mango Export Supply Chain Disruption & Financial Loss Simulator")
st.caption("Monte Carlo risk analysis for Pakistani mango exports. Model outputs are conditional on the assumptions shown; they are not forecasts until calibrated with shipment-level data.")

with st.expander("Trade-statistics classification safeguard", expanded=False):
    st.warning("Do not report HS-6 code 080450 as mango-only exports. It combines guavas, mangoes and mangosteens. Pakistan PCT codes distinguish mangoes (08045020), frozen mango (08045040) and mango pulp (08045050). Verify the tariff edition for the reporting year.")

with st.sidebar:
    st.header("Shipment & model assumptions")
    variety = st.selectbox("Mango variety", ["Sindhri", "White Chaunsa", "Anwar Ratol"])
    quantity = st.number_input("Shipment quantity (kg)", min_value=100.0, value=10000.0, step=500.0)
    selling_price = st.number_input("Current expected market price (PKR/kg)", min_value=1.0, value=250.0, step=5.0)
    st.markdown("**Base route-stage durations (illustrative)**")
    inland_days = st.number_input("Inland: Multan → Karachi (days)", min_value=0.0, value=2.0, step=0.5)
    port_days = st.number_input("Karachi port handling/dwell (days)", min_value=0.0, value=1.5, step=0.5)
    sea_days = st.number_input("Sea: Karachi → UAE (days)", min_value=0.0, value=4.5, step=0.5)
    base_days = inland_days + port_days + sea_days
    st.caption(f"Total base transit time: {base_days:.1f} days")
    delay_mean = st.number_input("Mean additional route delay (days)", min_value=0.0, value=2.0, step=0.5)
    delay_std = st.number_input("Route-delay standard deviation (days)", min_value=0.0, value=1.5, step=0.5)
    temperature = st.number_input("Inland/port ambient exposure (°C)", min_value=0.0, value=28.0, step=1.0)
    sea_temperature = st.number_input("Sea-leg reefer-air assumption (°C)", min_value=0.0, value=8.0, step=1.0)
    volatility = st.slider("Annual market-price volatility (%)", 0, 100, 25) / 100
    jump_event_rate = st.slider("Expected disruption events per shipment", 0.00, 0.30, 0.04, 0.01)
    salvage = st.number_input("Salvage value (PKR/affected kg)", min_value=0.0, value=20.0, step=5.0)
    simulations = st.select_slider("Monte Carlo simulations", options=[1000, 5000, 10000, 25000, 50000], value=10000)
    seed = st.number_input("Random seed (reproducibility)", min_value=0, value=42, step=1)


with st.expander('Synthetic demonstration dataset (not real shipment records)', expanded=False):
    st.warning('Artificial records for software testing only. They are not exporter records, sensor observations, research measurements or empirical evidence.')
    demo_n = st.number_input('Number of synthetic shipments', min_value=1, max_value=10000, value=250, step=25)
    demo_seed = st.number_input('Synthetic data seed', min_value=0, value=42, step=1, key='synthetic_seed')
    if st.button('Generate synthetic demonstration data'):
        demo_shipments, demo_temperatures = generate_synthetic_dataset(int(demo_n), int(demo_seed))
        st.success(f'Generated {len(demo_shipments):,} synthetic shipments and {len(demo_temperatures):,} synthetic temperature observations.')
        st.dataframe(demo_shipments.head(10), hide_index=True, width='stretch')
        st.download_button('Download synthetic shipments CSV', demo_shipments.to_csv(index=False), 'synthetic_demo_shipments.csv', 'text/csv')
        st.download_button('Download synthetic temperature CSV', demo_temperatures.to_csv(index=False), 'synthetic_demo_temperature_observations.csv', 'text/csv')

st.subheader("Stochastic Monte Carlo policy analysis")
st.info("The default deterioration coefficients, variety sensitivity multipliers, delay distributions, jump probabilities, price drift/volatility and policy costs are illustrative placeholders. Replace them with sourced and calibrated values before commercial or academic claims.")

config = SimulationConfig(
    quantity_kg=quantity,
    initial_price_pkr_per_kg=selling_price,
    variety=variety,
    base_transit_days=base_days,
    inland_base_days=inland_days,
    port_base_days=port_days,
    sea_base_days=sea_days,
    delay_mean_days=delay_mean,
    delay_std_days=delay_std,
    ambient_temperature_c=temperature,
    sea_temperature_c=sea_temperature,
    annual_price_volatility=volatility,
    jump_event_rate=jump_event_rate,
    salvage_price_pkr_per_kg=salvage,
    simulations=int(simulations),
    seed=int(seed),
)
policy_df, results = compare_policies(config)
baseline = results["Baseline"]
baseline_metrics = baseline["metrics"]

a, b, c, d = st.columns(4)
a.metric("Expected baseline loss", f"PKR {baseline_metrics['expected_loss_pkr']:,.0f}")
b.metric("95% VaR", f"PKR {baseline_metrics['var_pkr']:,.0f}")
c.metric("95% CVaR", f"PKR {baseline_metrics['cvar_pkr']:,.0f}")
d.metric("Expected unsaleable", f"{baseline['unsaleable_kg'].mean():,.0f} kg")

st.caption("VaR 95% is the 95th percentile of simulated loss. CVaR 95% is the mean loss in the upper 5% tail. Results are simulation distributions, not guarantees. Disruption events are generated using a Poisson count with the selected expected number of events per shipment.")
st.markdown("#### Route-stage profile")
stage_summary = pd.DataFrame({
    "Route stage": list(baseline["stage_names"]),
    "Base duration (days)": [inland_days, port_days, sea_days],
    "Mean simulated duration incl. delay/disruption (days)": baseline["stage_days"].mean(axis=0),
    "Mean stage delay (days)": baseline["stage_delay_days"].mean(axis=0),
    "Assumed stage temperature (°C)": baseline["stage_temperature_c"].mean(axis=0),
})
st.dataframe(stage_summary.round(2), hide_index=True, width="stretch")
st.caption("Stage delay mean and variance are allocated from the aggregate route-delay inputs (50% inland, 30% port, 20% sea). Route-wide disruption time is allocated in proportion to base stage duration. Temperature values are ambient assumptions for inland/port and reefer-air assumptions at sea, not measured mango pulp temperatures.")

left, right = st.columns(2)
with left:
    st.markdown("#### Expected loss by operating policy")
    st.plotly_chart(px.bar(policy_df, x="Policy", y="Expected loss (PKR)"), width="stretch")
with right:
    st.markdown("#### Tail risk by operating policy")
    tail_df = policy_df.melt(id_vars="Policy", value_vars=["VaR 95% (PKR)", "CVaR 95% (PKR)"], var_name="Risk metric", value_name="Loss (PKR)")
    st.plotly_chart(px.bar(tail_df, x="Policy", y="Loss (PKR)", color="Risk metric", barmode="group"), width="stretch")

st.markdown("#### Policy comparison")
st.dataframe(policy_df.round(2), hide_index=True, width="stretch")
st.download_button("Download policy comparison (CSV)", policy_df.to_csv(index=False), "mango_policy_risk_comparison.csv", "text/csv")

st.subheader("Sensitivity analysis — which assumptions move expected loss?")
st.caption("One-at-a-time scenario analysis around the current Baseline inputs. Each parameter is moved to a transparent low/high value while other inputs are held fixed. This is not a forecast or statistical confidence interval.")
with st.spinner("Running low/base/high sensitivity scenarios..."):
    sensitivity_df = run_sensitivity_analysis(config)
sensitivity_long = sensitivity_df.melt(
    id_vars="Parameter",
    value_vars=["Low change vs base (PKR)", "High change vs base (PKR)"],
    var_name="Scenario",
    value_name="Change in expected loss (PKR)",
)
sensitivity_long["Scenario"] = sensitivity_long["Scenario"].map({
    "Low change vs base (PKR)": "Low assumption",
    "High change vs base (PKR)": "High assumption",
})
st.plotly_chart(
    px.bar(
        sensitivity_long,
        x="Change in expected loss (PKR)",
        y="Parameter",
        color="Scenario",
        barmode="group",
        orientation="h",
        title="Change in expected baseline loss versus current assumptions",
    ),
    width="stretch",
)
st.dataframe(sensitivity_df.round(2), hide_index=True, width="stretch")
st.download_button(
    "Download sensitivity analysis (CSV)",
    sensitivity_df.to_csv(index=False),
    "mango_sensitivity_analysis.csv",
    "text/csv",
)

st.subheader("Numerical model verification")
st.caption("Reproducible mathematical checks of the simulation engine. These checks test implementation behaviour under controlled assumptions; they do not compare predictions with observed shipments and do not establish real-world accuracy.")
with st.expander("Run verification checks", expanded=False):
    verification_checks = st.select_slider(
        "Number of verification samples",
        options=[10000, 25000, 50000, 100000, 200000],
        value=50000,
    )
    if st.button("Run numerical verification"):
        verification_df = run_model_verification(config, int(verification_checks))
        passed_checks = int((verification_df["Status"] == "PASS").sum())
        total_checks = len(verification_df)
        if passed_checks == total_checks:
            st.success(f"All {passed_checks}/{total_checks} numerical checks passed.")
        else:
            st.warning(f"{passed_checks}/{total_checks} numerical checks passed. Review rows marked CHECK.")
        st.dataframe(verification_df, hide_index=True, width="stretch")
        st.download_button(
            "Download verification report (CSV)",
            verification_df.to_csv(index=False),
            "mango_model_verification_report.csv",
            "text/csv",
        )
        st.info("Interpretation: PASS means the code behaved consistently with the mathematical properties tested. It is not evidence that the illustrative coefficients match real mango shipments.")

selected_policy = st.selectbox("Inspect simulated loss distribution", list(results.keys()))
selected = results[selected_policy]
loss_frame = pd.DataFrame({"Simulated financial loss (PKR)": selected["losses"]})
st.plotly_chart(px.histogram(loss_frame, x="Simulated financial loss (PKR)", nbins=60, title=f"{selected_policy}: Monte Carlo loss distribution"), width="stretch")

st.markdown("#### Current single-scenario calculator (deterministic)")
with st.expander("Open simple affected-quantity calculation"):
    loss_pct = st.slider("Quantity rendered unsaleable (%)", 0.0, 100.0, 10.0, 0.5)
    salvage_price = st.number_input("Recovery / salvage value (PKR per affected kg)", min_value=0.0, value=0.0, step=5.0)
    extra_cost = st.number_input("Additional disruption costs (PKR)", min_value=0.0, value=0.0, step=1000.0)
    result = calculate_loss(quantity, selling_price, loss_pct, salvage_price, extra_cost)
    st.metric("Deterministic estimated loss", f"PKR {result['total_loss_pkr']:,.0f}")
    st.write({"affected_quantity_kg": result["affected_quantity_kg"], "gross_product_loss_pkr": result["gross_product_loss_pkr"], "salvage_recovery_pkr": result["salvage_recovery_pkr"], "additional_costs_pkr": result["additional_costs_pkr"]})

st.warning("Scientific limitations: the model uses illustrative coefficients and variety multipliers, a simplified cumulative temperature-time hazard, a GBM price process and compound-Poisson disruption shocks. Route stages are represented separately, but weather/port events are not yet correlated across stages. No shipment sensor temperatures, calibrated shelf-life curves, insurance, exchange-rate risk or contract penalties are included. Outdoor weather and reefer-air assumptions are not equivalent to mango pulp temperature.")
st.caption("Data integrity: keep official statistics, published research, observed shipment data, estimated parameters and synthetic scenario assumptions separately labelled. Do not present illustrative outputs as empirically validated predictions.")
