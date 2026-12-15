
"""Legacy research helpers; not an application inference entrypoint.

These notebook-era functions require externally injected training globals and
use a different PCA path. Application callers must use src.services instead.
Retained for research provenance; do not initialize a second pipeline here.
"""
import numpy as np
import pandas as pd


def normalize_embedding(x):

    x = np.asarray(x, dtype=np.float32).reshape(1, -1)

    norm = np.linalg.norm(
        x,
        axis=1,
        keepdims=True
    )

    return np.divide(
        x,
        norm,
        out=np.zeros_like(x),
        where=norm > 1e-12
    )


def predict_total_demand(raw_features):

    feature_df = pd.DataFrame(
        [raw_features]
    ).reindex(columns=RAW_FEATURES)

    if feature_df.isna().any().any():

        missing = feature_df.columns[
            feature_df.isna().any()
        ].tolist()

        raise ValueError(
            f"Missing or invalid model features: {missing}"
        )

    X = preprocessor.transform(feature_df)

    assert np.isfinite(X).all()

    prediction = np.asarray(
        regression_model.predict(X),
        dtype=np.float64
    ).reshape(-1)

    if TARGET_SCALE == "Log":

        prediction = np.expm1(prediction)

    prediction = np.maximum(prediction, 0)

    return float(prediction[0])


def reconcile_weekly(weekly_predictions, total):

    weekly_predictions = np.maximum(
        np.asarray(
            weekly_predictions,
            dtype=float
        ),
        0
    )

    total = max(float(total), 0.0)

    weekly_sum = weekly_predictions.sum()

    shares = np.asarray(
        weekly_config["historical_weekly_shares"],
        dtype=float
    )

    if weekly_sum > 0:

        shares = weekly_predictions / weekly_sum

    elif shares.sum() > 0:

        shares = shares / shares.sum()

    else:

        shares = np.ones(4) / 4

    return shares * total


def predict_weekly_demand(X, total):

    from src.weekly_metadata import weekly_method_id
    method = weekly_method_id(weekly_config["selected_method"])

    if method == "historical_allocation":

        raw_weekly = (
            np.asarray(
                weekly_config["historical_weekly_shares"],
                dtype=float
            ) * total
        )

    elif method == "reconciled_lightgbm":

        raw_weekly = []

        for target in WEEKLY_TARGETS:

            model = weekly_models[target]

            pred = np.asarray(
                model.predict(X),
                dtype=float
            ).reshape(-1)[0]

            pred = np.expm1(pred)

            raw_weekly.append(
                max(float(pred), 0)
            )

        raw_weekly = np.asarray(raw_weekly)

    else:

        raise ValueError(
            f"Unsupported weekly method: {method}"
        )

    return reconcile_weekly(
        raw_weekly,
        total
    )


def generate_prediction_interval(total, level=90):

    quantiles = uncertainty_config["quantiles"]

    selected = next(
        (
            q for q in quantiles
            if int(q["Interval Level"]) == int(level)
        ),
        None
    )

    if selected is None:

        raise ValueError(
            f"Prediction interval level {level} is unavailable."
        )

    lower = max(
        0,
        total + float(selected["Lower Quantile"])
    )

    upper = max(
        lower,
        total + float(selected["Upper Quantile"])
    )

    return {
        "lower": float(lower),
        "upper": float(upper),
        "width": float(upper - lower),
        "level": level
    }


def recommend_inventory(
    total,
    upper,
    policy="Balanced"
):

    margin = max(
        float(upper) - float(total),
        0
    )

    factors = {
        "Conservative": 0.0,
        "Balanced": 0.5,
        "High Availability": 1.0
    }

    if policy not in factors:

        raise ValueError(
            f"Invalid inventory policy: {policy}"
        )

    safety_stock = int(
        np.ceil(factors[policy] * margin)
    )

    recommended = int(
        np.ceil(total) + safety_stock
    )

    return {
        "policy": policy,
        "safety_stock": safety_stock,
        "recommended_stock": recommended,
        "uncertainty_margin": float(margin)
    }


def generate_pca_features(
    image_vector,
    text_vector,
    has_image,
    has_text
):

    # Image PCA

    if has_image:

        image_values = image_pca.transform(
            image_vector
        )[0]

    else:

        image_values = np.zeros(
            image_pca.n_components_,
            dtype=np.float32
        )

    # Text PCA

    if has_text:

        text_values = text_pca.transform(
            text_vector
        )[0]

    else:

        text_values = np.zeros(
            text_pca.n_components_,
            dtype=np.float32
        )

    features = {}

    for i, value in enumerate(image_values):

        features[f"image_pca_{i:03d}"] = float(value)

    for i, value in enumerate(text_values):

        features[f"text_pca_{i:03d}"] = float(value)

    return features


def predict_from_embeddings(
    image_vector,
    text_vector,
    has_image,
    has_text,
    product_type,
    launch_date
):

    # --------------------------------------------------------
    # A. Validate Inputs
    # --------------------------------------------------------

    if not has_image and not has_text:

        raise ValueError(
            "At least one modality is required."
        )

    image_vector = np.asarray(
        image_vector,
        dtype=np.float32
    ).reshape(1, -1)

    text_vector = np.asarray(
        text_vector,
        dtype=np.float32
    ).reshape(1, -1)

    assert image_vector.shape[1] == aligned_image.shape[1]

    assert text_vector.shape[1] == aligned_text.shape[1]

    assert np.isfinite(image_vector).all()

    assert np.isfinite(text_vector).all()

    # --------------------------------------------------------
    # B. Normalize Embeddings
    # --------------------------------------------------------

    image_vector = normalize_embedding(
        image_vector
    )

    text_vector = normalize_embedding(
        text_vector
    )

    # --------------------------------------------------------
    # C. Generate Historical Features
    # --------------------------------------------------------

    raw_features, neighbors = (
        tf.build_new_product_features(
            image_vector[0],
            text_vector[0],
            has_image,
            has_text,
            launch_date,
            product_type,
            profiles,
            aligned_image,
            aligned_text,
            TRAINING_CUTOFF,
            TOP_K
        )
    )

    # --------------------------------------------------------
    # D. Convert Features to Dictionary
    # --------------------------------------------------------

    if isinstance(raw_features, pd.DataFrame):

        if len(raw_features) != 1:

            raise ValueError(
                "Expected a single-row feature DataFrame."
            )

        raw_features = raw_features.iloc[0].to_dict()

    elif isinstance(raw_features, pd.Series):

        raw_features = raw_features.to_dict()

    if not isinstance(raw_features, dict):

        raise TypeError(
            "Feature generator must return a dictionary, "
            "Series or single-row DataFrame."
        )

    raw_features = raw_features.copy()

    # --------------------------------------------------------
    # E. Generate and Merge PCA Features
    # --------------------------------------------------------

    pca_features = generate_pca_features(
        image_vector,
        text_vector,
        has_image,
        has_text
    )

    raw_features.update(pca_features)

    # --------------------------------------------------------
    # F. Validate Exact Feature Schema
    # --------------------------------------------------------

    missing = [
        feature
        for feature in RAW_FEATURES
        if feature not in raw_features
    ]

    if missing:

        raise ValueError(
            f"Missing model features ({len(missing)}): "
            f"{missing[:30]}"
        )

    feature_df = pd.DataFrame(
        [raw_features]
    ).reindex(
        columns=RAW_FEATURES
    )

    # Validate numeric values

    for col in feature_df.columns:
        if col != "product_type_name":
            feature_df[col] = pd.to_numeric(
                feature_df[col], errors="coerce"
            )

    if feature_df.isna().any().any():

        invalid = feature_df.columns[
            feature_df.isna().any()
        ].tolist()

        raise ValueError(
            f"Invalid or missing feature values: {invalid[:30]}"
        )

    if not np.isfinite(
        feature_df.select_dtypes(include=np.number).to_numpy(dtype=float)
    ).all():

        raise ValueError(
            "Non-finite values detected in inference features."
        )

    # --------------------------------------------------------
    # G. Transform Features
    # --------------------------------------------------------

    X = preprocessor.transform(
        feature_df
    )

    assert np.isfinite(X).all()

    expected_model_features = getattr(
        regression_model,
        "n_features_in_",
        None
    )

    if (
        expected_model_features is not None
        and X.shape[1] != expected_model_features
    ):

        raise ValueError(
            f"Preprocessor output: {X.shape[1]}, "
            f"Model expects: {expected_model_features}"
        )

    # --------------------------------------------------------
    # H. Predict Total Demand
    # --------------------------------------------------------

    prediction = np.asarray(
        regression_model.predict(X),
        dtype=float
    ).reshape(-1)

    if TARGET_SCALE == "Log":

        prediction = np.expm1(prediction)

    total = float(
        np.maximum(prediction[0], 0)
    )

    if not np.isfinite(total):

        raise ValueError(
            "Invalid total demand prediction."
        )

    # --------------------------------------------------------
    # I. Predict Weekly Demand
    # --------------------------------------------------------

    weekly = predict_weekly_demand(
        X,
        total
    )

    if not np.isclose(
        weekly.sum(),
        total,
        atol=1e-5
    ):

        raise ValueError(
            "Weekly predictions do not reconcile with total demand."
        )

    # --------------------------------------------------------
    # J. Prediction Interval
    # --------------------------------------------------------

    interval = generate_prediction_interval(
        total,
        level=90
    )

    # --------------------------------------------------------
    # K. Inventory Recommendation
    # --------------------------------------------------------

    inventory = recommend_inventory(
        total,
        interval["upper"],
        policy=inventory_config["default_policy"]
    )

    # --------------------------------------------------------
    # L. Similar Historical Products
    # --------------------------------------------------------

    similar_products = {}

    for method, rows in neighbors.items():

        if not isinstance(rows, pd.DataFrame):

            rows = pd.DataFrame(rows)

        available_columns = [
            col
            for col in [
                "article_id",
                "demand_4w",
                "similarity"
            ]
            if col in rows.columns
        ]

        similar_products[method] = (
            rows[available_columns]
            .head(TOP_K)
            .to_dict("records")
        )

    # --------------------------------------------------------
    # M. Final Result
    # --------------------------------------------------------

    return {

        "expected_demand": total,

        "weekly_demand": weekly.tolist(),

        "prediction_interval": interval,

        "inventory": inventory,

        "similar_products": similar_products,

        "features": raw_features

    }
