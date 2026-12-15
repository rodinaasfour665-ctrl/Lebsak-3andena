
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

from PIL import Image
from datetime import date

st.set_page_config(
    page_title="TrendPilot",
    page_icon="📈",
    layout="wide"
)

st.title("TrendPilot")
st.caption("Multimodal Fashion Demand Intelligence")

st.markdown(
    "Forecast new fashion product demand using "
    "Computer Vision, NLP and historical demand intelligence."
)

st.divider()

st.header("New Product Analysis")

left, right = st.columns(2)

with left:

    uploaded_image = st.file_uploader(
        "Upload Product Image",
        type=["png", "jpg", "jpeg"]
    )

    if uploaded_image:

        from src.input_validation import load_image, InvalidImageError
        try:
            image = load_image(uploaded_image.getvalue())
            st.image(image, caption="Uploaded Product", use_container_width=True)
        except InvalidImageError as error:
            st.error(str(error))
            st.stop()

with right:

    product_name = st.text_input("Product Name")

    product_type = st.text_input("Product Category")

    description = st.text_area(
        "Product Description",
        height=130
    )

    launch_date = st.date_input(
        "Expected Launch Date",
        value=date.today()
    )

    category_confirmed = st.checkbox("I confirm the selected product category")
    review_acknowledged = st.checkbox("I have reviewed any image–text conflict and confirm my correction")

st.divider()

if st.button(
    "Generate Demand Forecast",
    type="primary",
    use_container_width=True
):

    if uploaded_image is None:
        st.error("Please upload a product image.")

    elif not description.strip():
        st.error("Please enter a product description.")

    elif not product_type.strip():
        st.error("Please enter a product category.")

    else:

        try:

            from src.services import predict_validated_product

            with st.spinner("Analyzing product..."):

                analysis = predict_validated_product(
                    image=image,
                    product_name=product_name,
                    product_type=product_type,
                    description=description,
                    launch_date=launch_date,
                    category_confirmed=category_confirmed,
                    review_acknowledged=review_acknowledged
                )

            st.write("AI category suggestions (uncalibrated decision scores):")
            st.dataframe(pd.DataFrame(analysis["recognition"]["top_categories"]))
            if analysis["status"] == "CONFIRMATION_REQUIRED":
                st.warning("Confirm the product category before forecasting.")
                st.stop()
            if analysis["status"] == "REVIEW_REQUIRED":
                for warning in analysis["validation"]["warnings"]:
                    st.warning(warning)
                st.stop()
            result = analysis["forecast"]
            if analysis["validation"]["warnings"]:
                for warning in analysis["validation"]["warnings"]:
                    st.warning("Reviewed conflict: " + warning)

            st.success("Analysis completed.")

            st.subheader("Demand Forecast")

            a, b, c = st.columns(3)

            a.metric(
                "Expected Demand",
                f"{result['expected_demand']:.0f} units"
            )

            b.metric(
                "Recommended Stock",
                f"{result['inventory']['recommended_stock']} units"
            )

            c.metric(
                "Safety Stock",
                f"{result['inventory']['safety_stock']} units"
            )

            st.subheader("Weekly Demand")

            weekly_df = pd.DataFrame({
                "Week": [
                    "Week 1",
                    "Week 2",
                    "Week 3",
                    "Week 4"
                ],
                "Predicted Demand": result["weekly_demand"]
            })

            fig = px.bar(
                weekly_df,
                x="Week",
                y="Predicted Demand",
                title="Expected Weekly Product Demand"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.subheader("Prediction Uncertainty")

            if result["uncertainty"]["interval_width_exceeds_point_estimate"]:
                st.warning("High uncertainty: the interval width exceeds the demand estimate. Policy stock is not a guaranteed purchasing recommendation.")

            interval = result["prediction_interval"]

            st.write(
                f"90% prediction interval: "
                f"{interval['lower']:.1f} – "
                f"{interval['upper']:.1f} units"
            )

            st.subheader("Inventory Recommendation")

            st.write(
                "Selected Policy:",
                result["inventory"]["policy"]
            )

            st.write(
                "Recommended Stock:",
                result["inventory"]["recommended_stock"]
            )

            st.subheader("Similar Historical Products")

            for method, products in result["similar_products"].items():

                with st.expander(method.title() + " Retrieval"):

                    if products:

                        st.dataframe(
                            pd.DataFrame(products),
                            use_container_width=True
                        )

                    else:

                        st.info("No historical analogs found.")

        except Exception as error:

            st.error(
                f"Prediction failed: {error}"
            )

            st.exception(error)

st.divider()

st.caption(
    "TrendPilot — Multimodal Cold-Start Demand Forecasting"
)
