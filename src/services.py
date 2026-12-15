"""Public framework-independent application services.

Only public model resources are cached. Every result belongs to its caller;
navigation and session persistence remain the responsibility of the UI.
"""
from copy import deepcopy
from src.runtime import ART, INFERENCE_LOCK, serialized
from src.category_normalization import load_categories, normalize_category, category_key
from src.input_validation import load_image, validate_product_inputs, InputValidationError
from dataclasses import dataclass
from hashlib import sha256

@dataclass(frozen=True)
class ImageFeatures:
    fingerprint: str
    vector: object

@serialized
def image_features(image):
    from src.encoder_adapter import encode_image
    if not isinstance(image, bytes):
        raise InputValidationError('Reusable image features require original image bytes')
    return ImageFeatures(sha256(image).hexdigest(), encode_image(load_image(image)))

def _vector(image, features):
    import numpy as np
    if not isinstance(features, ImageFeatures) or not isinstance(image, bytes) or features.fingerprint != sha256(image).hexdigest():
        raise InputValidationError('Image features do not match the uploaded image')
    vector = np.asarray(features.vector)
    if vector.shape != (1280,) or not np.isfinite(vector).all():
        raise InputValidationError('Invalid EfficientNet representation')
    return vector


def supported_categories():
    return load_categories()

def search_similar_products(**kwargs):
    """Standalone retrieval has no forecasting or confirmation prerequisite."""
    from src.similarity import search
    return search(**kwargs)


@serialized
def recognize_product(image, top_k=3, *, features=None):
    if features is not None:
        from src.product_recognition import recognize_embedding
        return recognize_embedding(_vector(image, features), top_k=top_k)
    from src.product_recognition import recognize_product as recognize
    return recognize(load_image(image), top_k=top_k)


@serialized
def check_product_consistency(image, product_name, product_type, description, *, features=None):
    from src.product_consistency import check_product_consistency as check
    category = validate_product_inputs(product_name, product_type, description)
    recognition = recognize_product(image, features=features) if features is not None else None
    return check(load_image(image), product_name, category, description, recognition=recognition)


@serialized
def predict_validated_product(image, product_name, product_type, description, launch_date,
                              category_confirmed=False, review_acknowledged=False, *, features=None, progress_callback=None):
    from src.progress import emit
    if not isinstance(category_confirmed, bool) or not isinstance(review_acknowledged, bool):
        raise InputValidationError("Category confirmation and review acknowledgement must be booleans.")
    # Reject unknown nonempty categories even if confirmation is not yet given.
    category = normalize_category(product_type) if category_key(product_type) else ""
    if category_confirmed and category:
        if launch_date is None:
            raise InputValidationError("Launch date is required for forecasting.")
        validate_product_inputs(product_name, category, description, launch_date)
    product_image = load_image(image)
    from src.encoder_adapter import encode_image, build_product_text
    from src.product_recognition import recognize_embedding
    from src.product_consistency import check_product_consistency as check
    emit(progress_callback,'visual','running')
    image_vector = _vector(image, features) if features is not None else encode_image(product_image)
    recognition = recognize_embedding(image_vector, top_k=3)
    emit(progress_callback,'visual','complete','Reused image representation' if features is not None else 'Image encoded locally')
    if not category_confirmed or not category:
        return {"status": "CONFIRMATION_REQUIRED", "recognition": recognition, "forecast": None}
    emit(progress_callback,'validation','running')
    validation = check(product_image, product_name, category, description, recognition=recognition)
    if not validation["can_continue"] and not review_acknowledged:
        emit(progress_callback,'validation','blocked','Explicit review is required')
        return {"status": "REVIEW_REQUIRED", "recognition": recognition,
                "validation": validation, "forecast": None}
    emit(progress_callback,'validation','complete','Explicit review retained' if not validation['can_continue'] else 'Confirmation and consistency gates checked')
    from src.forecasting import predict_new_product
    forecast = predict_new_product(product_image, product_name, category, description,
                                   launch_date, _image_vector=image_vector, progress_callback=progress_callback)
    if forecast["feature_audit"]["product_type_used"] != category:
        raise RuntimeError("Confirmed category was not propagated to forecasting.")
    return {"status": "SUCCESS", "recognition": recognition, "validation": validation,
            "review_acknowledged": review_acknowledged, "confirmed_product_type": category,
            "prepared_text": build_product_text(product_name, category, description), "forecast": forecast}


def historical_results(result):
    """Read completed results without triggering retrieval or forecasting again."""
    forecast = _completed_forecast(result)
    return deepcopy(forecast["similar_products"])


def inventory_results(result):
    return deepcopy(_completed_forecast(result)["inventory"])


def _completed_forecast(result):
    if result.get("status") != "SUCCESS" or result.get("forecast") is None:
        raise InputValidationError("A completed analysis is required.")
    return result["forecast"]


@serialized
def historical_metadata(article_ids):
    """Read only matching public metadata. Never cache private request/results."""
    import pandas as pd
    ids = list(dict.fromkeys(str(value) for value in article_ids))
    if not ids:
        return []
    columns = ["article_id", "prod_name", "product_type_name", "detail_desc"]
    catalog = pd.read_parquet(ART / "multimodal_catalog.parquet", columns=columns,
                              filters=[("article_id", "in", ids)])
    return catalog.to_dict("records")
