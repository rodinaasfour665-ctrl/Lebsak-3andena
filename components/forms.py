"""Bridge temporary widget keys to durable session-local analysis fields."""
import streamlit as st
from components.common import workspace


def field_key(field):
    return f"tp_input_{workspace().current.analysis_id}_{field}"


def initialize_field(field):
    key = field_key(field)
    if key not in st.session_state:
        st.session_state[key] = getattr(workspace().current, field)
    return key


def commit_field(field, key):
    a = workspace().current
    a.update(**{field: st.session_state[key]})
    for gate in ["category_confirmed", "review_acknowledged"]:
        st.session_state[field_key(gate)] = getattr(a, gate)


def upload_changed(key):
    upload = st.session_state.get(key)
    a = workspace().current
    a.set_image(upload.getvalue() if upload is not None else None, upload.name if upload is not None else "")
    for field in ["product_type", "category_confirmed", "review_acknowledged"]:
        st.session_state.pop(field_key(field), None)


def text_field(field, label, multiline=False):
    key = initialize_field(field)
    widget = st.text_area if multiline else st.text_input
    return widget(label, key=key, on_change=commit_field, args=(field, key))


def checkbox_field(field, label):
    key = initialize_field(field)
    return st.checkbox(label, key=key, on_change=commit_field, args=(field, key))
