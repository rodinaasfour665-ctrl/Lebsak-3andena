"""Experimental single-product, four-week empirical inventory simulation."""
from decimal import Decimal, InvalidOperation, ROUND_FLOOR
import numpy as np
from src.experimental_distribution import demand_distribution, quantile


def decimal_value(value, name):
    try:
        if isinstance(value,bool):
            raise ValueError(f"{name} must be numeric")
        result = Decimal(str(value))
        if not result.is_finite():
            raise ValueError(f"{name} must be finite")
        return result
    except (InvalidOperation, TypeError) as error:
        raise ValueError(f"Invalid {name}") from error


def quantity(value, name):
    result = decimal_value(value,name)
    if result < 0 or result != result.to_integral_value() or result > 2**53:
        raise ValueError(f"{name} must be a nonnegative integer within exact numeric range")
    return int(result)


def business_inputs(cost, price, salvage, budget, existing_inventory):
    c,p,s = (decimal_value(value,name) for value,name in [(cost,"unit cost"),(price,"selling price"),(salvage,"salvage")])
    b = None if budget is None else decimal_value(budget,"budget")
    if not c > 0 or not p > c or not 0 <= s < c or (b is not None and b < 0):
        raise ValueError("Require price > cost > salvage >= 0 and nonnegative budget (or None for unconstrained)")
    return c,p,s,b,quantity(existing_inventory,"existing inventory")


def outcomes(samples, order, cost, price, salvage, budget, existing):
    order = quantity(order,"order quantity")
    stock = existing + order
    sold = float(np.minimum(samples,stock).mean())
    excess = float(np.maximum(stock-samples,0).mean())
    shortage = float(np.maximum(samples-stock,0).mean())
    mean = float(samples.mean())
    investment = cost * order
    remaining = None if budget is None else budget-investment
    return {"order_quantity":order,"existing_stock":existing,"total_planned_stock":stock,
        "required_investment":str(investment),"remaining_budget":None if remaining is None else str(remaining),
        "within_budget":budget is None or investment <= budget,
        "estimated_stockout_risk":float(np.mean(samples > stock)),
        "estimated_overstock_risk":float(np.mean(samples < stock)),
        "estimated_cycle_service_level":float(np.mean(samples <= stock)),
        "expected_excess_units":excess,"expected_shortage_units":shortage,"expected_sold_units":sold,
        "estimated_fill_rate":sold/mean if mean else 1.0,
        "simulated_economic_loss":float(price-cost)*shortage+float(cost-salvage)*excess,
        "simulated_net_proceeds":float(price)*sold+float(salvage)*excess-float(investment),
        "net_proceeds_assumption":"Excludes acquisition costs of existing inventory; simulated net proceeds are not actual business profit.",
        "zero_demand_fill_rate_convention":"1.0 when empirical mean demand is zero"}


def decide(samples, *, cost, price, salvage, budget, existing_inventory=0, strategy="economic", service_level=.9, order_quantity=0):
    c,p,s,b,existing = business_inputs(cost,price,salvage,budget,existing_inventory)
    samples = np.asarray(samples)
    if samples.ndim != 1 or not len(samples) or not np.isfinite(samples).all() or (samples < 0).any():
        raise ValueError("Invalid empirical demand samples")
    ratio = (p-c)/(p-s)
    affordable = None if b is None else int((b/c).to_integral_value(rounding=ROUND_FLOOR))
    target = None
    if strategy == "economic":
        target = quantile(samples,float(ratio))
    elif strategy == "availability":
        level = decimal_value(service_level,"service level")
        if not 0 < level < 1:
            raise ValueError("Service level must lie strictly between zero and one")
        target = quantile(samples,float(level))
    elif strategy != "what_if":
        raise ValueError("Unknown inventory strategy")
    unconstrained = max(target-existing,0) if target is not None else quantity(order_quantity,"order quantity")
    order = unconstrained if affordable is None or strategy == "what_if" else min(unconstrained,affordable)
    result = outcomes(samples,order,c,p,s,b,existing)
    result.update({"strategy":strategy,"critical_ratio":float(ratio),"underage_cost":str(p-c),"overage_cost":str(c-s),
        "unconstrained_stock_target":target,"unconstrained_order_quantity":unconstrained,
        "affordable_units":affordable,"budget_binding":b is not None and unconstrained > affordable,
        "planning_horizon_weeks":4,"budget_scope":"one product","experimental":True,"production_approval":False})
    if strategy == "availability":
        feasible = result["estimated_cycle_service_level"] + 1e-12 >= float(level)
        result.update({"requested_service_level":float(level),"service_level_feasible":feasible,
            "additional_budget_required":str(max(c*unconstrained-b,Decimal(0))) if b is not None else "0",
            "service_message":"Requested estimated cycle service level is feasible." if feasible else "Budget is insufficient to reach the requested estimated cycle service level."})
    return result


def simulate(point_forecast, *, experimental_opt_in=False, **inputs):
    samples, distribution = demand_distribution(point_forecast, experimental_opt_in=experimental_opt_in)
    result = decide(samples,**inputs)
    return {**distribution,**result}
