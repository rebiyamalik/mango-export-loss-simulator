import numpy as np


def calculate_risk_metrics(losses, confidence=0.95):
    values = np.asarray(losses, dtype=float).reshape(-1)
    if (
        values.size == 0
        or not np.all(np.isfinite(values))
        or not np.isfinite(confidence)
        or not 0 < confidence < 1
        or np.any(values < 0)
    ):
        raise ValueError("Losses must be finite, non-negative and non-empty; confidence must be between 0 and 1.")

    var = float(np.quantile(values, confidence, method="linear"))
    # Average exactly the worst (1-confidence) fraction of observations.
    # Fractional boundary weighting avoids over-counting ties at VaR.
    ordered = np.sort(values)[::-1]
    tail_mass = (1.0 - confidence) * ordered.size
    whole = int(np.floor(tail_mass))
    fraction = tail_mass - whole
    tail_sum = float(np.sum(ordered[:whole]))
    if fraction > 0 and whole < ordered.size:
        tail_sum += fraction * float(ordered[whole])
    cvar = tail_sum / tail_mass

    return {
        "expected_loss_pkr": float(np.mean(values)),
        "median_loss_pkr": float(np.median(values)),
        "var_pkr": var,
        "cvar_pkr": float(cvar),
        "probability_any_loss": float(np.mean(values > 0)),
        "p95_loss_pkr": float(np.quantile(values, 0.95, method="linear")),
    }
