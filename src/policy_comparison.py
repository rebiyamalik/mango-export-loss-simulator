"""Compare policies on paired random scenarios for fair scenario analysis."""
import pandas as pd
from monte_carlo import POLICIES, simulate_policy

def compare_policies(config):
    rows, results = [], {}
    for name in POLICIES:
        result = simulate_policy(config, name)
        results[name] = result
        m = result["metrics"]
        rows.append({
            "Policy": name,
            "Expected loss (PKR)": m["expected_loss_pkr"],
            "VaR 95% (PKR)": m["var_pkr"],
            "CVaR 95% (PKR)": m["cvar_pkr"],
            "Spoilage probability (%)": (result["unsaleable_kg"] > 0).mean()*100,
            "Expected unsaleable (kg)": result["unsaleable_kg"].mean(),
            "Expected downgrade (kg)": result["downgraded_kg"].mean(),
            "Policy cost (PKR)": result["policy_cost_pkr"],
        })
    baseline = results["Baseline"]
    for row in rows:
        row["Avoided spoilage vs baseline (kg)"] = baseline["unsaleable_kg"].mean() - results[row["Policy"]]["unsaleable_kg"].mean()
        row["Net savings vs baseline (PKR)"] = baseline["metrics"]["expected_loss_pkr"] - row["Expected loss (PKR)"]
    return pd.DataFrame(rows), results
