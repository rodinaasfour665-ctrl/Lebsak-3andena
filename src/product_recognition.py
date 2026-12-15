
import joblib
import numpy as np

from pathlib import Path
from src.encoder_adapter import encode_image
from src.runtime import shared_resource, serialized

ART = Path(__file__).resolve().parent.parent / "artifacts"

CLASSIFIER_PATH = (
    ART
    / "product_classification"
    / "fashion_product_classifier.pkl"
)


@shared_resource
def load_classifier():
    from src.category_normalization import load_categories
    classifier = joblib.load(CLASSIFIER_PATH)
    if tuple(classifier.classes_) != load_categories():
        raise ValueError("Classifier labels differ from the canonical category configuration.")
    return classifier


@serialized
def recognize_product(image, top_k=3):
    from src.input_validation import load_image
    return recognize_embedding(encode_image(load_image(image)), top_k=top_k)


@serialized
def recognize_embedding(embedding, top_k=3):

    classifier = load_classifier()

    # Extract features from the actual uploaded image

    embedding = np.asarray(
        embedding,
        dtype=np.float32
    ).reshape(1, -1)

    if embedding.shape != (1, 1280) or not np.isfinite(embedding).all():
        raise ValueError("Invalid recognition embedding.")

    # Obtain classification decision scores

    scores = classifier.decision_function(
        embedding
    )[0]

    classes = classifier.classes_

    if not np.isfinite(scores).all():
        raise ValueError("Non-finite classifier decision scores.")

    top_k = min(
        max(int(top_k), 1),
        len(classes)
    )

    indices = np.argsort(
        -scores,
        kind="stable"
    )[:top_k]

    suggestions = []

    for rank, idx in enumerate(indices, start=1):

        suggestions.append({

            "rank": rank,

            "product_type": str(
                classes[idx]
            ),

            "decision_score": float(
                scores[idx]
            )
        })

    return {

        "suggested_type": suggestions[0]["product_type"],

        "top_categories": suggestions,

        "requires_confirmation": True,

        "classifier": "Linear_SVM",

        "embedding_dimension": 1280,

        "scores_are_probabilities": False
    }


# Preserve one canonical module for legacy bare imports.
if __name__ == "product_recognition":
    import importlib
    import sys
    sys.modules[__name__] = importlib.import_module("src.product_recognition")
