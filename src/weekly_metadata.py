"""Correct active labels without rewriting historical configuration artifacts."""
METHOD_ID = "reconciled_lightgbm"
METHOD_LABEL = "Reconciled LightGBM"


def weekly_method_id(value):
    if value in (METHOD_ID, METHOD_LABEL, "Reconciled Random Forest"):
        return METHOD_ID
    if value in ("Historical Allocation", "historical_allocation"):
        return "historical_allocation"
    raise ValueError(f"Unsupported weekly method: {value}")
