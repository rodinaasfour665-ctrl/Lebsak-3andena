import streamlit as st
from components.common import header, workspace
from components.navigation import go
from components.forms import initialize_field, commit_field, upload_changed, text_field, checkbox_field, field_key
from application.workflow import recognize, prepare_job
from src import services

w = workspace()
a = w.current
header("03", "Add Product", "Upload your design. Describe it, confirm its category, then explore its visual characteristics.")
if a.analysis_status == "OUTDATED":
    st.info("Inputs changed. The previous forecast is outdated; generate a new analysis to see current results.")
left, right = st.columns([1, 1.4], gap="large")
with left:
    upload_key = f"tp_upload_{a.analysis_id}"
    st.file_uploader("Product image", type=["jpg", "jpeg", "png"], key=upload_key,
                     on_change=upload_changed, args=(upload_key,), help="JPG or PNG, at most 10 MiB and 25 million pixels.")
    if a.image_bytes:
        try:
            services.load_image(a.image_bytes)
            st.image(a.image_bytes, caption=a.image_filename or "Uploaded product", width="stretch")
            if not a.recognition_result or a.recognition_fingerprint != a.image_fingerprint:
                with st.spinner("Recognizing the product category from the image…"):
                    recognize(a)
                st.session_state[field_key("product_type")] = a.product_type
            st.subheader("AI category suggestions")
            st.dataframe(a.recognition_result["top_categories"], hide_index=True, width="stretch")
            st.caption("Linear SVM decision scores are not probabilities. These suggestions can be wrong and require your confirmation.")
        except Exception as error:
            a.error_message = f"Category recognition could not finish: {error}"
            st.error(a.error_message)
            st.caption("Correct the upload or use Retry Recognition. Your text inputs are preserved.")
            if st.button("Retry Recognition"):
                a.recognition_fingerprint = ""
                st.rerun()
    else:
        st.info("Upload a product photograph to obtain real AI suggestions.")

with right:
    text_field("product_name", "Product name")
    text_field("product_type", "Product category")
    with st.expander("Supported categories"):
        st.write(", ".join(services.supported_categories()))
    if a.product_type:
        try:
            st.caption("Canonical model category: " + services.normalize_category(a.product_type))
        except ValueError as error:
            st.warning(str(error))
    checkbox_field("category_confirmed", "I confirm the selected product category")
    text_field("description", "Product description", multiline=True)
    date_key = initialize_field("launch_date")
    st.date_input("Launch date", key=date_key, on_change=commit_field, args=("launch_date", date_key))
    color = st.text_input('Color (optional business metadata)',value=a.business_inputs.get('color',''),key='color_'+a.analysis_id)
    price = st.number_input('Selling price (optional)',min_value=0.0,value=float(a.business_inputs.get('selling_price',0)),key='price_'+a.analysis_id)
    cost = st.number_input('Production cost (optional)',min_value=0.0,value=float(a.business_inputs.get('production_cost',0)),key='cost_'+a.analysis_id)
    a.business_inputs={'color':color,'selling_price':price,'production_cost':cost}
    st.caption('Price and cost are business inputs only; they do not change demand-model features. Zero means unspecified.')
    checkbox_field("review_acknowledged", "I reviewed the consistency warnings and confirm my correction")
    st.caption("Consistency uses image classification and keyword rules; styling context, complementary garments and negation may require manual review.")

if a.validation_result:
    for warning in a.validation_result["warnings"]:
        st.warning(warning)
    for note in a.validation_result["notes"]:
        st.caption(note)
    if a.validation_result["can_continue"]:
        st.success("No category conflict detected by the current rules.")
if a.error_message:
    st.error(a.error_message)
check, generate = st.columns(2)
with check:
    if st.button("Check Product Consistency"):
        try:
            category = services.validate_product_inputs(a.product_name, a.product_type, a.description, a.launch_date)
            if not category or not a.category_confirmed:
                a.analysis_status = "CONFIRMATION_REQUIRED"
                a.error_message = "Confirm the selected category before continuing."
            else:
                with st.spinner("Checking image and product details…"):
                    a.validation_result = services.check_product_consistency(a.image_bytes, a.product_name, category, a.description, features=a.image_features)
                a.validation_fingerprint = a.fingerprint()
                a.analysis_status = "DRAFT" if a.validation_result["can_continue"] else "REVIEW_REQUIRED"
                a.error_message = ""
        except Exception as error:
            a.error_message = str(error)
        st.rerun()
with generate:
    if st.button("Continue to Visual Analysis", type="primary"):
        try:
            services.load_image(a.image_bytes)
            category=services.validate_product_inputs(a.product_name,a.product_type,a.description,a.launch_date)
            if not category or not a.category_confirmed:
                a.analysis_status='CONFIRMATION_REQUIRED'
                raise ValueError('Confirm the selected category before continuing.')
            from application.persistence import save_product
            save_product(a)
            go('visual')
        except Exception as error:
            a.error_message=str(error)
            st.error(a.error_message)

if st.button('Save Product Details'):
    try:
        services.load_image(a.image_bytes)
        if not a.product_name.strip():raise ValueError('Give your product a name before saving.')
        if a.product_type.strip():services.normalize_category(a.product_type)
        from application.persistence import save_product
        save_product(a)
        st.success('Product details saved locally. Previous analysis snapshots are unchanged.')
    except Exception as error:st.error(str(error))
