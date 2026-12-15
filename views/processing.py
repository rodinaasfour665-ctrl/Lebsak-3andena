import streamlit as st
from components.common import header, workspace
from components.navigation import go
from application.workflow import execute_pending, prepare_job
from components.editorial import product
from src.progress import STAGES
from html import escape

w = workspace()
a = w.current
header("03", "Bringing the signals together", "The validated pipeline runs locally on CPU. This may take a moment on first use.")
if a.image_bytes:
    photo, stages = st.columns([1,1.25],gap='large')
    with photo:
        product(a)
        st.subheader(a.product_name)
    with stages:
        st.subheader('Product Intelligence Studio')
        stage_view=st.empty()
    def paint(event=None):
        current={row['stage']:row for row in a.processing_events}
        rows=[]
        for key,label in STAGES:
            item=current.get(key,{});status=item.get('status','waiting')
            icon={'complete':'✓','running':'◉','blocked':'!','failed':'!','waiting':'○'}.get(status,'○')
            rows.append(f'<div class="processing-stage {status}"><span class="dot">{icon}</span><div><strong>{escape(label)}</strong><small>{escape(item.get("detail",status.title()))}</small></div></div>')
        stage_view.html(''.join(rows))
    paint()
else:
    paint=None
if a.has_current_result():
    go("results")
if a.analysis_status == "VALIDATED" and a.pending_job:
    with st.spinner("Running the real image/text, retrieval, forecasting and inventory pipeline…"):
        status = execute_pending(w, progress=paint)
    if status == "SUCCESS":
        go("results")
else:
    status = execute_pending(w, progress=paint)
if status == "NO_PENDING_JOB":
    st.info("No validated analysis job is pending. Complete the product details in the Studio first.")
elif status == "INTERRUPTED":
    st.warning("This job was already started. It may have been interrupted by navigation or a rerun. It will not restart automatically; retry explicitly or return to the Studio.")
elif status in {"CONFIRMATION_REQUIRED", "REVIEW_REQUIRED"}:
    st.warning(a.error_message)
    for warning in (a.validation_result or {}).get("warnings", []):
        st.warning(warning)
elif status == "FAILED":
    st.error(a.error_message or "The analysis failed. Your inputs are preserved.")
elif status == "OUTDATED":
    st.warning("Inputs changed during processing. Return to the Studio to create a current forecast.")
st.caption("Stage updates follow actual execution, including reuse of the existing image representation. No estimated percentages or artificial delays.")
left, right = st.columns(2)
with left:
    if status in {"FAILED", "INTERRUPTED"} and st.button("Retry Analysis", type="primary"):
        if prepare_job(w) == "VALIDATED":
            go("processing")
        else:
            go("studio")
with right:
    if st.button("Return to Product Analysis"):
        go("studio")
