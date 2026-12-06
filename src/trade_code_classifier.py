"""Classify Pakistan trade tariff codes without overstating mango exports.

HS-6 080450 is an aggregate category for guavas, mangoes and mangosteens.
Pakistan's national PCT tariff splits this category into more specific codes.
Always retain the source tariff edition and raw code with trade observations.
"""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class TradeCodeClassification:
    raw_code: str
    normalized_code: str
    commodity_group: str
    reporting_label: str
    mango_specific: bool
    data_status: str


# Pakistan PCT codes shown in the FBR Customs Tariff FY 2025-26.
# The TIPP may display the same codes with an additional trailing "0000".
PCT_DESCRIPTIONS = {
    "08045010": ("guava", "Guavas", False),
    "08045020": ("mango", "Mangoes (PCT 08045020)", True),
    "08045030": ("mangosteen", "Mangosteens", False),
    "08045040": ("mango", "Frozen mango (PCT 08045040)", True),
    "08045050": ("mango", "Mango pulp (PCT 08045050)", True),
    "08045090": ("other_unclassified", "Other under 080450 (not confirmed mango)", False),
}


def normalize_trade_code(code: object) -> str:
    """Return digits only; preserve leading zeroes when input is a string."""
    if code is None:
        return ""
    # Spreadsheet imports sometimes turn numeric codes into strings ending .0.
    value = str(code).strip()
    if re.fullmatch(r"\d+\.0+", value):
        value = value.split(".", 1)[0]
    return re.sub(r"\D", "", value)


def classify_trade_code(code: object) -> TradeCodeClassification:
    """Classify an HS/PCT code and flag whether it can be reported as mango-specific."""
    normalized = normalize_trade_code(code)

    if normalized == "080450":
        return TradeCodeClassification(
            str(code), normalized, "mixed_guava_mango_mangosteen",
            "Guavas, mangoes and mangosteens (combined HS-6; NOT mango-only)",
            False, "mixed_commodity_aggregate",
        )

    # Accept PCT code plus TIPP's trailing statistical zeros, but do not
    # infer a commodity from an unknown suffix.
    pct_code = normalized[:8] if len(normalized) >= 8 else normalized
    if pct_code in PCT_DESCRIPTIONS and normalized.startswith("080450"):
        group, label, is_mango = PCT_DESCRIPTIONS[pct_code]
        return TradeCodeClassification(
            str(code), normalized, group, label, is_mango,
            "mango_specific_code" if is_mango else "not_mango_specific",
        )

    if normalized.startswith("080450"):
        return TradeCodeClassification(
            str(code), normalized, "unknown_080450_subcode",
            "Unrecognised 080450 subcode; do not report as mango",
            False, "unverified_subcode",
        )

    return TradeCodeClassification(
        str(code), normalized, "outside_080450",
        "Outside the 080450 commodity group",
        False, "not_classified_by_this_rule",
    )


def require_mango_specific_code(code: object) -> TradeCodeClassification:
    """Return classification only for explicitly mango-specific PCT codes.

    Raises ValueError for aggregate, non-mango, unknown or unrelated codes.
    """
    result = classify_trade_code(code)
    if not result.mango_specific:
        raise ValueError(
            f"Trade code {code!r} cannot be reported as mango-specific: "
            f"{result.reporting_label} [{result.data_status}]"
        )
    return result


def annotate_trade_rows(rows, code_column: str = "commodity_code"):
    """Add classification columns to a pandas-like DataFrame without changing values."""
    if code_column not in rows.columns:
        raise KeyError(f"Missing required trade-code column: {code_column}")

    classifications = rows[code_column].map(classify_trade_code)
    result = rows.copy()
    result["commodity_group"] = classifications.map(lambda item: item.commodity_group)
    result["reporting_label"] = classifications.map(lambda item: item.reporting_label)
    result["mango_specific"] = classifications.map(lambda item: item.mango_specific)
    result["data_status"] = classifications.map(lambda item: item.data_status)
    return result
