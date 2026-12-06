"""Financial risk metrics for simulated loss distributions."""
import numpy as np

def calculate_risk_metrics(losses, confidence=0.95):
    values = np.asarray(losses, dtype=float)
    if values.size == 0 or not 0 < confidence < 1 or not np.all(np.isfinite(values)):
        raise ValueError("Losses must be finite and non-empty; confidence must be between 0 and 1.")
    var = float(np.quantile(values, confidence))
    tail = values[values >= var]
    return {
        "expected_loss_pkr": float(np.mean(values)),
        "median_loss_pkr": float(np.median(values)),
        "var_pkr": var,
        "cvar_pkr": float(np.mean(tail)),
        "probability_any_loss": float(np.mean(values > 0)),
        "p95_loss_pkr": float(np.quantile(values, 0.95)),
    }
