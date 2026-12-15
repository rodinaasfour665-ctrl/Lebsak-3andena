"""Shared session-local opt-in UI; imports scientific resources only on use."""
import streamlit as st

WARNING = ("Experimental decision-support simulation. Historical backtesting showed promising results, "
    "but retrospective evaluation did not satisfy all acceptance criteria. Stockout risk may be "
    "underestimated. Results should not be treated as guaranteed purchase recommendations.")


def opt_in(analysis):
    st.warning(WARNING)
    st.caption("Retrospective diagnostic checks: 2/6 passed. Production approval: FALSE. No independent external validation. Standard-scenario stockout estimates underestimated observed frequency by about 21.27 percentage points.")
    key = "experimental_opt_in_" + analysis.analysis_id
    # This is a permanent session value, independent of page widget cleanup.
    stored = key + "_stored"
    st.session_state[key] = st.session_state.get(stored, False)
    def changed():
        st.session_state[stored] = st.session_state[key]
    return st.checkbox("Enable experimental distribution and inventory simulations", key=key, on_change=changed)


def interval(analysis):
    if opt_in(analysis):
        from src.experimental_distribution import demand_distribution
        try:
            _, info = demand_distribution(analysis.forecast_result["forecast"]["expected_demand"], experimental_opt_in=True)
        except (ValueError, OSError) as error:
            st.error(f"Experimental distribution is unavailable: {error}")
            return
        from components.editorial import stats
        lower,upper=info['prediction_interval']
        stats([('Experimental interval',f'{lower}–{upper}','units · nominal 90% · Grouped Scaled')])
        st.caption("This is distinct from the original default residual interval. Neither has a guaranteed coverage probability.")
