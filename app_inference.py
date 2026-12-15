"""Compatibility entrypoint for direct low-level forecasts.

Application hosts should use src.services.predict_validated_product so category
confirmation and consistency review are enforced. No models load on import.
"""
import sys
from pathlib import Path

# Compatibility with older scripts importing modules from src by bare name.
_src = str(Path(__file__).resolve().parent / "src")
if _src not in sys.path:
    sys.path.insert(0, _src)


def predict_new_product(image, product_name, product_type, description, launch_date):
    from src.forecasting import predict_new_product as predict
    return predict(image, product_name, product_type, description, launch_date)


def __getattr__(name):
    # Legacy diagnostic access remains lazy and uses the same resource instances.
    public = {"preprocessor", "regression_model", "image_pca", "text_pca", "profiles",
              "image_embeddings", "text_embeddings", "RAW_FEATURES", "TARGET_SCALE",
              "weekly_models", "weekly_targets", "feature_config", "model_config",
              "weekly_config", "uncertainty_config", "inventory_config", "temporal_config"}
    if name in public:
        from src.resources import get_forecast_resources
        return getattr(get_forecast_resources(), name)
    raise AttributeError(name)
