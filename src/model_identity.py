"""Immutable public artifact version identities; no deserialization or AI load."""
from functools import lru_cache
from pathlib import Path
from hashlib import sha256
import json

@lru_cache(maxsize=1)
def model_identity():
    root=Path(__file__).resolve().parents[1]/'artifacts'
    config=json.loads((root/'final_model_config.json').read_text(encoding='utf-8'))
    return {'regression_config':config,'regression_artifact_sha256':sha256((root/'final_regression_model.pkl').read_bytes()).hexdigest(),
            'identity_scope':'Original serialized regression artifact and configuration; weekly method in forecast provenance'}
