"""Process-wide serialization and offline settings; no framework imports."""
import os
from functools import lru_cache, wraps
from pathlib import Path
from threading import RLock

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "artifacts"
INFERENCE_LOCK = RLock()


def configure_offline():
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                     HF_HUB_DISABLE_TELEMETRY="1", TOKENIZERS_PARALLELISM="false")


def serialized(function):
    @wraps(function)
    def wrapped(*args, **kwargs):
        with INFERENCE_LOCK:
            return function(*args, **kwargs)
    return wrapped


def shared_resource(function):
    # Lock OUTSIDE lru_cache: concurrent first calls cannot load duplicates.
    cached = lru_cache(maxsize=1)(function)
    wrapped = serialized(cached)
    wrapped.cache_info = cached.cache_info
    return wrapped


def load_json(name):
    import json
    with (ART / name).open(encoding="utf-8") as stream:
        return json.load(stream)


configure_offline()
