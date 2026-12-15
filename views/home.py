"""Approved layered homepage, with real component navigation and native fallback."""
import streamlit as st
from components.fashion_home import render
from components.navigation import go

render(home=True)
with st.expander("Accessible native navigation"):
    if st.button("Open Product Analysis Studio"):
        go("studio")
