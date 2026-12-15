"""Deterministic statements from recorded outputs; no causal/business invention."""
def summarize(forecast):
    values=forecast['weekly_demand'];peak=max(range(len(values)),key=values.__getitem__)
    share=values[peak]/forecast['expected_demand'] if forecast['expected_demand'] else 0
    interval=forecast['prediction_interval']
    return [f"The point forecast is {forecast['expected_demand']:.3f} units over four weeks.",
            f"Week {peak+1} is the highest predicted week, representing {share:.1%} of the reconciled total.",
            f"The original nominal {interval['level']}% interval spans {interval['lower']:.3f}–{interval['upper']:.3f} units; it has no formal coverage guarantee.",
            'Historical neighbors provide evidence from observed sales, not proof of future market growth or unconstrained demand.']
