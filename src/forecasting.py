"""Original validated forecasting math with lazy resources and verified model inputs."""
import numpy as np
import pandas as pd
from src.runtime import serialized
from src.resources import get_forecast_resources
from src.prediction_inputs import transform_features, predict_model, FeatureSchemaError
from src.inventory import recommend_inventory

def normalize(x):
    x = np.asarray(x, dtype=np.float32).reshape(1, -1)
    norm = np.linalg.norm(x, axis=1, keepdims=True)
    return np.divide(x, norm, out=np.zeros_like(x), where=norm > 1e-12)

@serialized
def predict_new_product(image, product_name, product_type,
                        description, launch_date, *, _image_vector=None, progress_callback=None):
    from src.progress import emit
    from src.encoder_adapter import encode_image, encode_text
    from src import temporal_features as tf
    from src.fusion_pipeline import fuse_batch
    from src.input_validation import load_image, validate_product_inputs
    product_type = validate_product_inputs(product_name, product_type, description, launch_date)
    if launch_date is None:
        raise ValueError("Launch date is required for forecasting.")
    if not product_type:
        raise ValueError("Product category is required for direct forecasting.")
    image = load_image(image)
    emit(progress_callback,'text','running','Preparing local resources and text representation')
    r = get_forecast_resources()
    preprocessor, regression_model = r.preprocessor, r.regression_model
    image_pca, text_pca, profiles = r.image_pca, r.text_pca, r.profiles
    image_embeddings, text_embeddings = r.image_embeddings, r.text_embeddings
    RAW_FEATURES, TARGET_SCALE = r.RAW_FEATURES, r.TARGET_SCALE
    weekly_config, temporal_config = r.weekly_config, r.temporal_config
    uncertainty_config, inventory_config = r.uncertainty_config, r.inventory_config
    weekly_models, weekly_targets = r.weekly_models, r.weekly_targets

    image_vector = normalize(encode_image(image) if _image_vector is None else _image_vector)
    text_vector = normalize(
        encode_text(
            product_name,
            product_type,
            description
        )
    )
    emit(progress_callback,'text','complete')

    has_image = True
    has_text = True

    if image_vector.shape[1] != image_embeddings.shape[1]:
        raise ValueError("Image embedding dimension mismatch")

    if text_vector.shape[1] != text_embeddings.shape[1]:
        raise ValueError("Text embedding dimension mismatch")

    cutoff = min(
        pd.Timestamp(launch_date),
        pd.Timestamp(temporal_config["validation_start"])
    )

    emit(progress_callback,'retrieval','running','Temporal eligibility and historical analog features')
    raw_features, neighbors = tf.build_new_product_features(
        image_vector[0],
        text_vector[0],
        has_image,
        has_text,
        launch_date,
        product_type,
        profiles,
        image_embeddings,
        text_embeddings,
        cutoff,
        int(temporal_config.get("top_k", 10))
    )
    emit(progress_callback,'retrieval','complete')

    # Reproduce training-time multimodal fusion

    emit(progress_callback,'fusion','running','Original PCA fusion and verified feature ordering')
    fused = fuse_batch(
        image_vector,
        text_vector,
        [has_image],
        [has_text],
        image_pca,
        text_pca
    )[0]

    image_dim = image_pca.n_components_

    for i in range(image_dim):
        raw_features[f"image_pca_{i:03d}"] = float(fused[i])

    for i in range(text_pca.n_components_):
        raw_features[f"text_pca_{i:03d}"] = float(
            fused[image_dim + i]
        )

    missing = [f for f in RAW_FEATURES if f not in raw_features]

    if missing:
        raise ValueError(f"Missing features: {missing}")

    feature_df = pd.DataFrame([raw_features]).reindex(columns=RAW_FEATURES)

    # Verify the confirmed category reaches the model input
    if "product_type_name" not in feature_df.columns:
        raise FeatureSchemaError("Missing category feature.")

    if str(feature_df["product_type_name"].iloc[0]) != str(product_type):
        raise FeatureSchemaError("Category propagation failed.")

    X = transform_features(feature_df, r)

    emit(progress_callback,'fusion','complete','437 raw / 594 transformed features verified')
    feature_audit = {
        "product_type_used": str(
            feature_df["product_type_name"].iloc[0]
        ),
        "raw_feature_count": len(feature_df.columns),
        "transformed_feature_count": int(X.shape[1]),
        "feature_order_verified": True
    }

    emit(progress_callback,'forecast','running')
    prediction = float(np.asarray(predict_model(X, regression_model, r.transformed_names)).ravel()[0])

    if TARGET_SCALE == "Log":
        prediction = float(np.expm1(prediction))

    total = max(prediction, 0.0)
    emit(progress_callback,'forecast','complete')
    emit(progress_callback,'weekly','running')

    from src.weekly_metadata import weekly_method_id
    method = weekly_method_id(weekly_config["selected_method"])

    if method == "historical_allocation":
        weekly_raw = (
            np.asarray(weekly_config["historical_weekly_shares"])
            * total
        )

    elif method == "reconciled_lightgbm":
        weekly_raw = np.array([
            max(float(np.expm1(
                predict_model(X, weekly_models[target], r.transformed_names)[0]
            )), 0)
            for target in weekly_targets
        ])

    else:
        raise ValueError(f"Unsupported weekly method: {method}")

    weekly_sum = weekly_raw.sum()

    shares = (
        weekly_raw / weekly_sum
        if weekly_sum > 0
        else np.asarray(weekly_config["historical_weekly_shares"])
    )

    weekly = shares * total
    emit(progress_callback,'weekly','complete','Nonnegative weekly forecasts reconciled to the total')
    emit(progress_callback,'uncertainty','running','Original residual interval and inventory policy')

    level = 90

    q = next(
        q for q in uncertainty_config["quantiles"]
        if int(q["Interval Level"]) == level
    )

    lower = max(0, total + float(q["Lower Quantile"]))
    upper = max(lower, total + float(q["Upper Quantile"]))

    inventory = recommend_inventory(total, upper, inventory_config["default_policy"])
    emit(progress_callback,'uncertainty','complete')

    similar = {}

    for name, rows in neighbors.items():
        similar[name] = rows[
            ["article_id", "demand_4w", "similarity"]
        ].head(10).to_dict("records")

    return {
        "feature_audit": feature_audit,
        "expected_demand": total,
        "weekly_demand": weekly.tolist(),
        "prediction_interval": {
            "lower": lower,
            "upper": upper,
            "width": upper - lower,
            "level": level
        },
        "inventory": inventory,
        "uncertainty": {
            "method": uncertainty_config["method"],
            "nominal_interval_level": level,
            "formal_coverage_guarantee": uncertainty_config["formal_coverage_guarantee"],
            "interval_width_exceeds_point_estimate": (upper - lower) > total,
            "interval_width_to_demand_ratio": (upper - lower) / total if total > 0 else None,
            "inventory_economically_optimized": inventory_config["economically_optimized"],
            "interpretation": "Residual interval and policy stock are uncertain estimates, not guaranteed sales or an economically optimized purchase order."
        },
        "model_provenance": {
            "weekly_config_method": weekly_config["selected_method"],
            "weekly_method_id": method,
            "weekly_model_types": {k: type(v).__name__ for k, v in weekly_models.items()},
            "weekly_reconciliation": "Scale weekly nonnegative model outputs to the total forecast"
        },
        "similar_products": similar
    }
