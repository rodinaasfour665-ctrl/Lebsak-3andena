from html import escape
from pathlib import Path
import streamlit as st
from application.state import Workspace
from components.navigation import go

ROOT = Path(__file__).resolve().parents[1]


def workspace():
    if "tp_workspace" not in st.session_state:
        st.session_state.tp_workspace = Workspace()
    return st.session_state.tp_workspace


def shell(home=False):
    css = "\n".join((ROOT / "frontend/css" / name).read_text(encoding="utf-8") for name in
        ["tokens.css", "base.css", "components.css", "animations.css", "responsive.css"])
    st.html(f"<style>{css}</style>")
    st.html('<style>[data-testid="stHeader"],[data-testid="stSidebar"]{display:none!important}.stMainBlockContainer{padding-top:0!important;max-width:none!important}.stMainBlockContainer>div{gap:0!important}</style>')
    if home:
        st.html('<style>.stMainBlockContainer{padding:0!important}</style>')
    else:
        st.html('<style>'+ (ROOT/'frontend/css/product_studio.css').read_text(encoding='utf-8')+'</style>')
        st.html('<style>'+ (ROOT/'frontend/css/experience.css').read_text(encoding='utf-8')+'</style>')
        st.html('<style>'+ (ROOT/'frontend/css/catalog.css').read_text(encoding='utf-8')+'</style>')
        from components.fashion_home import render
        render(home=False)
        st.html('<style>.stMainBlockContainer{padding:0 3vw 4rem!important}.tp-page-header{padding-top:2rem}</style>')


def header(number, title, description):
    st.html(f'<div class="tp-page-header"><p class="tp-eyebrow">{escape(number)} / LEBSAK 3ANDENA</p>'
            f'<h1>{escape(title)}</h1><p>{escape(description)}</p></div>')


def new_analysis():
    workspace().new_analysis()
    go("studio")


def result_guard():
    a = workspace().current
    if not a.has_current_result():
        header("WORKSPACE", "Your next analysis starts here", "A current, completed forecast is needed to open this page.")
        if a.analysis_status == "OUTDATED":
            st.info("Product inputs changed. Generate a new forecast in the Studio.")
        else:
            st.info("Your session may be new or refreshed. Upload a product and confirm its details to begin.")
        if st.button("Start Analysis", type="primary"):
            go("studio")
        st.stop()
    return a


def product_summary(a):
    image, details = st.columns([1, 3])
    with image:
        st.image(a.image_bytes, caption="Uploaded product", width=180)
    with details:
        st.subheader(a.product_name)
        st.write("Confirmed category:", a.forecast_result["confirmed_product_type"])
        st.write("Launch date:", a.launch_date.isoformat())
        st.write(a.description)


def result_actions():
    columns = st.columns(4)
    for column, (label, route) in zip(columns, [("Explore Similar Products", "explorer"),
        ("Inventory Planning", "inventory"), ("Edit Product Details", "studio")]):
        with column:
            if st.button(label):
                go(route)
    with columns[3]:
        if st.button("Start New Analysis"):
            new_analysis()
