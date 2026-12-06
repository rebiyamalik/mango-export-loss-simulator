"""Transparent financial-loss calculations for mango export scenarios."""


def calculate_loss(
    shipment_quantity_kg: float,
    selling_price_pkr_per_kg: float,
    affected_quantity_pct: float,
    salvage_price_pkr_per_kg: float = 0.0,
    additional_costs_pkr: float = 0.0,
) -> dict:
    """Calculate estimated loss from affected product, salvage and extra costs.

    All inputs are scenario assumptions or sourced values supplied by the user.
    The function does not estimate real-world spoilage rates.
    """
    values = [
        shipment_quantity_kg,
        selling_price_pkr_per_kg,
        affected_quantity_pct,
        salvage_price_pkr_per_kg,
        additional_costs_pkr,
    ]
    if any(value < 0 for value in values):
        raise ValueError("Inputs cannot be negative.")
    if affected_quantity_pct > 100:
        raise ValueError("Affected quantity percentage cannot exceed 100.")

    affected = shipment_quantity_kg * affected_quantity_pct / 100
    gross_loss = affected * selling_price_pkr_per_kg
    salvage = affected * salvage_price_pkr_per_kg
    salvage = min(salvage, gross_loss)
    extra = additional_costs_pkr
    total = max(0.0, gross_loss - salvage) + extra

    return {
        "affected_quantity_kg": affected,
        "gross_product_loss_pkr": gross_loss,
        "salvage_recovery_pkr": salvage,
        "additional_costs_pkr": extra,
        "total_loss_pkr": total,
    }
