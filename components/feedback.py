import streamlit as st


def uncertainty(forecast):
    interval = forecast["prediction_interval"]
    st.write(f"Nominal {interval['level']}% residual-based interval: {interval['lower']:.3f}–{interval['upper']:.3f} units.")
    if forecast["uncertainty"]["interval_width_exceeds_point_estimate"]:
        st.warning("High uncertainty: the interval width exceeds the point estimate. Safety stock is a policy calculation, not a guaranteed purchase recommendation.")
    st.caption("Coverage is not guaranteed. Historical sales may be constrained by stock availability; they are not necessarily unconstrained demand.")
