"""TrendPilot multipage host. No API server, model load or inference at startup."""
import streamlit as st
from components.common import shell, workspace
from components.navigation import register_pages

st.set_page_config(page_title="Lebsak 3andena — Fashion Intelligence", layout="wide", initial_sidebar_state="collapsed")
workspace()
page = st.navigation(register_pages(), position="hidden")
st.session_state['tp_active_route'] = page.url_path or 'home'
shell(home=page.title == "Home")
page.run()
