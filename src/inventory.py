"""Existing policy arithmetic, kept separate from economic optimization."""
import math


def recommend_inventory(total, upper, policy="Balanced"):
    factors = {"Conservative": 0, "Balanced": 0.5, "High Availability": 1}
    if policy not in factors:
        raise ValueError(f"Unsupported inventory policy: {policy}")
    if not math.isfinite(total) or not math.isfinite(upper) or total < 0 or upper < total:
        raise ValueError("Inventory requires finite nonnegative demand and a valid upper bound.")
    safety = math.ceil(factors[policy] * max(upper - total, 0))
    return {"policy": policy, "safety_stock": safety,
            "recommended_stock": math.ceil(total) + safety}
