"""Verified positional mapping between fitted preprocessing and model schemas."""
from src.runtime import ROOT
from functools import lru_cache


class FeatureSchemaError(ValueError):
    pass


@lru_cache(maxsize=1)
def training_transformed_names():
    import json
    return tuple(json.loads((ROOT / "research_insights/person4_regression_outputs/final_model/transformed_feature_names.json").read_text(encoding="utf-8")))


def verify_training_schema(preprocessor, raw_features):
    if list(preprocessor.feature_names_in_) != list(raw_features):
        raise FeatureSchemaError("Raw feature order differs from the fitted preprocessor.")
    saved = list(training_transformed_names())
    generated = list(preprocessor.get_feature_names_out())
    if generated != saved or len(set(generated)) != len(generated):
        raise FeatureSchemaError("Transformed feature order differs from the training artifact.")
    return tuple(generated)


def prepare_prediction_input(values, model, transformed_names):
    import numpy as np
    import pandas as pd
    from scipy import sparse
    count = len(transformed_names)
    if tuple(transformed_names) != training_transformed_names():
        raise FeatureSchemaError("Transformed feature order differs from the training artifact.")
    if values.ndim != 2 or values.shape[1] != count or model.n_features_in_ != count:
        raise FeatureSchemaError("Transformed feature count differs from the fitted model.")
    names = list(model.feature_name_)
    generic = [f"Column_{i}" for i in range(count)]
    if names != generic and names != list(transformed_names):
        raise FeatureSchemaError("Model feature order has no verified positional mapping.")
    data = values.data if sparse.issparse(values) else np.asarray(values)
    if not np.isfinite(data).all():
        raise FeatureSchemaError("Non-finite transformed feature values.")
    if sparse.issparse(values):
        # sklearn's wrapper has no named sparse container. Keep the matrix
        # sparse and let predict_model use the native booster after validation.
        return values
    return pd.DataFrame(values, columns=names, copy=False)


def predict_model(values, model, transformed_names):
    from scipy import sparse
    prepared = prepare_prediction_input(values, model, transformed_names)
    if sparse.issparse(prepared):
        return model.booster_.predict(prepared, num_threads=model.n_jobs)
    return model.predict(prepared, validate_features=True)


def transform_features(frame, resources):
    if list(frame.columns) != list(resources.RAW_FEATURES):
        raise FeatureSchemaError("Raw inference feature order is invalid.")
    if frame.isna().any().any():
        raise FeatureSchemaError("Missing raw inference features.")
    return resources.preprocessor.transform(frame)
