"""One-time PRE-CHANGE capture. Refuses to overwrite original baseline evidence."""
import os
import sys
import json
import time
import hashlib
import warnings
from pathlib import Path
from runtime_metrics import memory_snapshot

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "tests/phase01"
OUT.mkdir(exist_ok=True)
target = OUT / "baseline.json"
if target.exists():
    raise SystemExit("Baseline already exists; refusing to overwrite pre-change evidence.")
os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1", TOKENIZERS_PARALLELISM="false")
started = time.perf_counter()
before = memory_snapshot()
import app_inference as inference
import numpy as np
from PIL import Image
report = {"import_seconds": time.perf_counter() - started, "before_import": before, "after_import": memory_snapshot(), "cases": []}
image = Image.open(ROOT / "demo/test_product.jpg").convert("RGB")
cases = [dict(product_name="Pink Layered Ruffle Gown", product_type="Dress", description="Pink floor-length evening dress with layered ruffles and a voluminous silhouette.", launch_date="2026-12-13"),
         dict(product_name="Rose Evening Gown", product_type="Dress", description="A pink evening gown with layered ruffles.", launch_date="2027-01-15")]
for index, inputs in enumerate(cases):
    frames = []
    original = inference.preprocessor.transform
    def capture(frame):
        frames.append(frame.copy())
        return original(frame)
    inference.preprocessor.transform = capture
    tick = time.perf_counter()
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter("always")
        try:
            result = inference.predict_new_product(image=image, **inputs)
        finally:
            inference.preprocessor.transform = original
        elapsed = time.perf_counter() - tick
        x = original(frames[0])
        np.save(OUT / f"baseline_transformed_{index}.npy", x)
        frames[0].to_json(OUT / f"baseline_raw_{index}.json", orient="split", double_precision=15)
        models = {"total": inference.regression_model, **inference.weekly_models}
        predictions = {k: v.predict(x).tolist() for k, v in models.items()}
    report["cases"].append({"inputs": inputs, "result": result, "raw_model_predictions": predictions,
                            "inference_seconds": elapsed, "warnings": sorted(set(str(w.message) for w in captured))})
report["after_inference"] = memory_snapshot()
report["elapsed_seconds"] = time.perf_counter() - started
report["artifact_sha256"] = {str(p.relative_to(ROOT)).replace("\\", "/"): hashlib.file_digest(p.open("rb"), "sha256").hexdigest() for p in sorted((ROOT / "artifacts").rglob("*")) if p.is_file()}
report["original_source_sha256"] = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in ["app_inference.py", "api.py", "validated_inference.py", "TrendPilot_V4.html"]}
target.write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k not in ["artifact_sha256", "cases", "original_source_sha256"]}, indent=2))
