"""Twelve public pages; URL paths never contain private analysis data."""
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
ROUTES = {
    "home": ("Home", "home.py"),
    "discover": ("Discover Products", "discover.py"),
    "studio": ("Add Product", "studio.py"),
    "visual": ("Visual Feature Intelligence", "visual.py"),
    "processing": ("Product Analysis", "processing.py"),
    "results": ("Forecast Results", "results.py"),
    "explorer": ("Similar Products", "explorer.py"),
    "inventory": ("Inventory Decision Studio", "inventory.py"),
    "insights": ("Product Insights", "insights.py"),
    "collection": ("My Collection", "collection.py"),
    "research": ("Research & Insights", "research.py"),
    "history": ("My Analyses", "history.py"),
}


def path(route):
    return str(ROOT / "views" / ROUTES[route][1])


def go(route,*,similarity_context=None):
    if route=='explorer':
        w=st.session_state.get('tp_workspace')
        context=similarity_context or ('evidence' if w is not None and w.current.has_current_result() else 'explore')
        st.session_state['tp_similarity_context']=context
        st.session_state.pop('tp_similarity_context_widget',None)
    st.switch_page(path(route))


def register_pages():
    return [st.Page(path(route), title=title, url_path=route, default=route == "home")
            for route, (title, _) in ROUTES.items()]
