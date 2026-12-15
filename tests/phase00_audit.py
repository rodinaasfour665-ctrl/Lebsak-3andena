"""Read-only model audit; writes evidence only under tests/phase00/."""
import os
import sys
import json
import time
import warnings
import platform
import importlib.metadata as metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                  HF_HUB_DISABLE_TELEMETRY="1", TOKENIZERS_PARALLELISM="false")
OUT = Path(os.environ.get("TRENDPILOT_AUDIT_OUTPUT", ROOT / "tests" / "phase00"))
OUT.mkdir(parents=True, exist_ok=True)
report = {"platform": platform.platform(), "python": sys.version, "checks": {}}
def check(name, condition):
    report["checks"][name] = bool(condition)
def save():
    (OUT / "audit_results.json").write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")

packages = ["torch", "torchvision", "scikit-learn", "lightgbm", "streamlit", "fastapi",
            "uvicorn", "python-multipart", "sentence-transformers", "transformers",
            "numpy", "pandas", "pyarrow", "httpx"]
report["packages"] = {p: metadata.version(p) for p in packages}
inventory = [{"path": str(p.relative_to(ROOT)).replace("\\", "/"), "bytes": p.stat().st_size}
             for folder in ["artifacts", "research_insights", "demo"]
             for p in sorted((ROOT / folder).rglob("*")) if p.is_file()]
(OUT / "artifact_inventory.json").write_text(json.dumps(inventory, indent=2), encoding="utf-8")
report["directory_bytes"] = {f: sum(x["bytes"] for x in inventory if x["path"].startswith(f + "/"))
                             for f in ["artifacts", "research_insights", "demo"]}
print("Environment and artifact inventory captured", flush=True)
save()

started = time.perf_counter()
with warnings.catch_warnings(record=True) as captured:
    warnings.simplefilter("always")
    import streamlit as st
    import streamlit.components.v2 as components_v2
    check("streamlit_navigation_api", all(hasattr(st, x) for x in ["Page", "navigation", "switch_page"]))
    check("streamlit_components_v2", callable(components_v2.component))
    import app_inference as inference
    import api
    import numpy as np
    from PIL import Image
    from validated_inference import predict_validated_product
    from product_consistency import check_product_consistency
    print("Models imported; executing validated reference inference", flush=True)
    report["import_seconds"] = time.perf_counter() - started
    inputs = dict(image=Image.open(ROOT / "demo/test_product.jpg").convert("RGB"),
                  product_name="Pink Layered Ruffle Gown", product_type="Dress",
                  description="Pink floor-length evening dress with layered ruffles and a voluminous silhouette.",
                  launch_date="2026-12-13")
    transformed = []
    original_transform = inference.preprocessor.transform
    def capture_transform(frame):
        values = original_transform(frame)
        transformed.append(values)
        return values
    inference.preprocessor.transform = capture_transform
    try:
        result = predict_validated_product(**inputs, category_confirmed=True)
    finally:
        inference.preprocessor.transform = original_transform
    report["reference_result"] = result
    check("reference_success", result["status"] == "SUCCESS")
    check("recognition_dress", result["recognition"]["suggested_type"] == "Dress")
    f = result["forecast"]
    check("total_reference", np.isclose(f["expected_demand"], 5.685413180477759, rtol=1e-8, atol=1e-8))
    check("weekly_reference", np.allclose(f["weekly_demand"], [2.002981461101966, 1.0252063178716009, 1.4043654770397231, 1.2528599244644683], rtol=1e-8, atol=1e-8))
    check("weekly_reconciliation", np.isclose(sum(f["weekly_demand"]), f["expected_demand"]))
    check("feature_counts", f["feature_audit"]["raw_feature_count"] == 437 and f["feature_audit"]["transformed_feature_count"] == 594)
    check("inventory_reference", f["inventory"]["safety_stock"] == 137 and f["inventory"]["recommended_stock"] == 143)
    check("interval_reference", f["prediction_interval"]["lower"] == 0 and abs(f["prediction_interval"]["upper"] - 277.717) < .001 and f["prediction_interval"]["level"] == 90)
    check("confirmation_gate", predict_validated_product(**inputs)["status"] == "CONFIRMATION_REQUIRED")
    conflict = dict(inputs, product_name="Cotton T-shirt", description="A casual t-shirt.")
    check("genuine_conflict_gate", predict_validated_product(**conflict, category_confirmed=True)["status"] == "REVIEW_REQUIRED")
    variants = ["Dress", "dress", "DRESS", "dReSs", " Dress ", "T-shirt", "Tshirt", "T SHIRT"]
    report["category_variants"] = {v: api.normalize_category(v) for v in variants}
    check("api_category_variants", list(report["category_variants"].values()) == ["Dress"] * 5 + ["T-shirt"] * 3)
    try:
        api.normalize_category("not-a-category")
        check("unknown_category_rejected", False)
    except api.HTTPException as exc:
        check("unknown_category_rejected", exc.status_code == 422)
    exact, flexible = api.load_category_lookup()
    report["ambiguous_normalized_keys"] = {k:v for k,v in flexible.items() if len(v)>1}
    report["lowercase_consistency"] = check_product_consistency(inputs["image"], inputs["product_name"], "dress", inputs["description"], recognition=result["recognition"])
    names = list(inference.preprocessor.get_feature_names_out())
    saved = json.loads((ROOT / "research_insights/person4_regression_outputs/final_model/transformed_feature_names.json").read_text())
    report["saved_feature_names_type"] = type(saved).__name__
    if isinstance(saved, dict):
        report["saved_feature_names_keys"] = list(saved)
    report["feature_names"] = {"generated_count": len(names), "generated_first": names[:5],
        "model_first": list(inference.regression_model.feature_name_)[:5],
        "model_matches_generated": names == list(inference.regression_model.feature_name_),
        "artifact_matches_generated": names == saved}
    check("raw_feature_order", list(inference.preprocessor.feature_names_in_) == inference.RAW_FEATURES)
    check("transformed_training_names", names == saved)
    import pandas as pd
    named_prediction = inference.regression_model.predict(pd.DataFrame(transformed[0], columns=names))
    unnamed_prediction = inference.regression_model.predict(transformed[0])
    check("named_input_prediction_parity", np.allclose(named_prediction, unnamed_prediction, rtol=0, atol=0))
    report["weekly_model_types"] = {k: type(v).__name__ for k,v in inference.weekly_models.items()}
    report["arrays"] = {k: {"shape": list(v.shape), "dtype": str(v.dtype), "bytes": v.nbytes, "memory_mapped": isinstance(v, np.memmap)} for k,v in [("image",inference.image_embeddings),("text",inference.text_embeddings)]}
    report["profiles"] = {"rows":len(inference.profiles), "columns":list(inference.profiles.columns), "memory_bytes":int(inference.profiles.memory_usage(deep=True).sum())}
    from fastapi.testclient import TestClient
    client = TestClient(api.app)
    check("api_health", client.get("/api/health").status_code == 200)
    check("api_118_categories", client.get("/api/categories").json()["total"] == 118)
    check("api_invalid_image", client.post("/api/recognize", files={"image": ("bad.jpg", b"invalid", "image/jpeg")}).status_code == 400)
    report["warnings"] = sorted(set(str(w.message) for w in captured))
report["elapsed_seconds"] = time.perf_counter() - started
save()
if sys.platform == "win32":
    import ctypes
    from ctypes import wintypes
    class Counters(ctypes.Structure):
        _fields_ = [("cb",wintypes.DWORD),("PageFaultCount",wintypes.DWORD)] + [(name,ctypes.c_size_t) for name in ["PeakWorkingSetSize","WorkingSetSize","QuotaPeakPagedPoolUsage","QuotaPagedPoolUsage","QuotaPeakNonPagedPoolUsage","QuotaNonPagedPoolUsage","PagefileUsage","PeakPagefileUsage"]]
    counters = Counters()
    counters.cb = ctypes.sizeof(counters)
    ctypes.windll.kernel32.GetCurrentProcess.restype = wintypes.HANDLE
    ctypes.windll.psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]
    if ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.windll.kernel32.GetCurrentProcess(), ctypes.byref(counters), counters.cb):
        report["windows_process_memory"] = {k:getattr(counters,k) for k in ["PeakWorkingSetSize","WorkingSetSize","PagefileUsage","PeakPagefileUsage"]}
save()
print(json.dumps({"checks":report["checks"], "seconds":report["elapsed_seconds"], "memory":report.get("windows_process_memory"), "warnings":report["warnings"]}, indent=2))
sys.exit(0 if all(report["checks"].values()) else 1)
