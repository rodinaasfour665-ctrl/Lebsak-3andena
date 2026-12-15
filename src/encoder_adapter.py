
import json
import re
import unicodedata

from pathlib import Path
from src.runtime import shared_resource, serialized

ART = Path(__file__).resolve().parent.parent / "artifacts"

with open(ART / "selected_text_encoder_config.json") as f:
    TEXT_CONFIG = json.load(f)

WEIGHTS = ART / "encoder_weights"


# -----------------------------------------
# Computer Vision Encoder
# -----------------------------------------

@shared_resource
def load_image_encoder():
    from src.selected_image_encoder import TrendPilotImageEncoder
    return TrendPilotImageEncoder(
        config_path=ART / "selected_image_encoder_config.json",
        device="cpu"
    )


@serialized
def encode_image(image):
    import numpy as np

    encoder = load_image_encoder()

    vector = encoder.encode(image)

    vector = np.asarray(vector, dtype=np.float32)

    if vector.shape != (1280,) or not np.isfinite(vector).all() or not np.isclose(np.linalg.norm(vector), 1.0, atol=1e-4):
        raise ValueError("Invalid normalized image embedding.")

    return vector





# -----------------------------------------
# NLP Encoder
# -----------------------------------------

@shared_resource
def load_text_encoder():
    from sentence_transformers import SentenceTransformer
    local_model = WEIGHTS / "sentence_bert"

    if (local_model / "modules.json").is_file():

        model = SentenceTransformer(
            str(local_model),
            device="cpu",
            local_files_only=True
        )

    else:

        raise FileNotFoundError("Local Sentence-BERT artifacts are missing; automatic downloads are disabled.")

    model.max_seq_length = TEXT_CONFIG["max_sequence_length"]

    return model


# -----------------------------------------
# Original NLP Text Preprocessing
# -----------------------------------------

def clean_text(value):
    import pandas as pd
    if value is None or pd.isna(value):
        return ""

    value = unicodedata.normalize("NFC", str(value))

    value = value.replace("\u00a0", " ")
    value = value.replace("\u200b", "")

    value = re.sub(r"\s+", " ", value).strip()

    missing_markers = {
        "", "nan", "none", "null",
        "n/a", "na", "unknown",
        "?", "-", "--", "-1"
    }

    if value.casefold() in missing_markers:
        return ""

    return value


def build_product_text(
    product_name,
    product_type,
    description,
    **metadata
):

    fields = dict(metadata)

    fields.update({
        "prod_name": product_name,
        "product_type_name": product_type,
        "detail_desc": description
    })

    def build(columns):

        unique = {}

        for column in columns:

            value = clean_text(fields.get(column))

            if value:
                unique.setdefault(value.casefold(), value)

        return ". ".join(unique.values())

    text = build(TEXT_CONFIG["source_columns"])

    if not text:

        text = build(
            TEXT_CONFIG["preprocessing"][
                "empty_template_fallback_columns"
            ]
        )

    if not text:
        raise ValueError("Product text is empty.")

    return text


@serialized
def encode_text(
    product_name,
    product_type,
    description,
    **metadata
):
    import numpy as np
    text = build_product_text(
        product_name,
        product_type,
        description,
        **metadata
    )

    model = load_text_encoder()

    vector = model.encode(
        text,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    vector = np.asarray(vector, dtype=np.float32)

    if vector.shape != (384,) or not np.isfinite(vector).all() or not np.isclose(np.linalg.norm(vector), 1.0, atol=1e-4):
        raise ValueError("Invalid normalized text embedding.")

    return vector


# Legacy bare imports resolve to the canonical module and its one resource cache.
if __name__ == "encoder_adapter":
    import importlib
    import sys
    sys.modules[__name__] = importlib.import_module("src.encoder_adapter")
