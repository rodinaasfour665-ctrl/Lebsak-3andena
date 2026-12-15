"""Fresh-process measurements comparable to the pre-change low-level baseline."""
import sys
import time
import json
from pathlib import Path
from runtime_metrics import memory_snapshot

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "tests/phase01"
baseline = json.loads((OUT / "baseline.json").read_text())
started = time.perf_counter()
report = {"before_import": memory_snapshot()}
tick = time.perf_counter()
import app_inference as inference
report["import_seconds"] = time.perf_counter() - tick
report["after_import"] = memory_snapshot()
report["heavy_imports_after_entrypoint_import"] = {name: name in sys.modules for name in ["torch", "sentence_transformers", "lightgbm", "pandas"]}
from PIL import Image
image = Image.open(ROOT / "demo/test_product.jpg").convert("RGB")
report["inference_seconds"] = []
for case in baseline["cases"]:
    tick = time.perf_counter()
    result = inference.predict_new_product(image=image, **case["inputs"])
    report["inference_seconds"].append(time.perf_counter() - tick)
report["after_inference"] = memory_snapshot()
report["total_process_seconds"] = time.perf_counter() - started
report["before"] = {k:baseline[k] for k in ["import_seconds", "before_import", "after_import", "after_inference", "elapsed_seconds"]}
report["before"]["inference_seconds"] = [case["inference_seconds"] for case in baseline["cases"]]
report["scope"] = "Two direct low-level forecasts using the same available image, with different text/date. Fresh Python processes, filesystem caches may be warm. Includes first-use loading; excludes test suite and artifact hashing. Not Linux/cloud measurements."
(OUT / "performance_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
