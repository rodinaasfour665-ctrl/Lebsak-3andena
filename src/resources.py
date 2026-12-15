"""Lazy shared trained forecasting resources. No user data is retained here."""
from types import SimpleNamespace
from src.runtime import ART, load_json, shared_resource


@shared_resource
def get_forecast_resources():
    import joblib
    import numpy as np
    import pandas as pd
    from src.prediction_inputs import verify_training_schema, prepare_prediction_input
    values = {name: load_json(filename) for name, filename in {
        "feature_config": "model_feature_columns.json", "model_config": "final_model_config.json",
        "weekly_config": "weekly_forecast_config.json", "uncertainty_config": "final_uncertainty_config.json",
        "inventory_config": "final_inventory_config.json", "temporal_config": "temporal_feature_config.json"}.items()}
    from src.weekly_metadata import weekly_method_id, METHOD_LABEL
    weekly = values["weekly_config"]
    weekly["historical_selected_method"] = weekly["selected_method"]
    weekly["method_id"] = weekly_method_id(weekly["selected_method"])
    if weekly["method_id"] == "reconciled_lightgbm":
        weekly["selected_method"] = METHOD_LABEL
    for name, filename in {"preprocessor": "regression_preprocessor.pkl", "regression_model": "final_regression_model.pkl",
                           "image_pca": "image_pca.pkl", "text_pca": "text_pca.pkl"}.items():
        values[name] = joblib.load(ART / filename)
    values["RAW_FEATURES"] = values["feature_config"]["raw_features"]
    values["TARGET_SCALE"] = values["model_config"]["target_scale"]
    values["weekly_targets"] = tuple(values["weekly_config"]["weekly_targets"])
    values["weekly_models"] = {target: joblib.load(ART / "weekly_models" / f"{target}_model.pkl") for target in values["weekly_targets"]}
    values["transformed_names"] = verify_training_schema(values["preprocessor"], values["RAW_FEATURES"])
    # Validate every persisted model, not only the total forecaster.
    for model in [values["regression_model"], *values["weekly_models"].values()]:
        prepare_prediction_input(np.zeros((1, len(values["transformed_names"]))), model, values["transformed_names"])
    values["profiles"] = pd.read_parquet(ART / "product_demand_profiles.parquet")
    from src.retrieval_resources import get_aligned_embeddings
    aligned=get_aligned_embeddings()
    values['image_embeddings']=aligned.image_embeddings
    values['text_embeddings']=aligned.text_embeddings
    return SimpleNamespace(**values)
