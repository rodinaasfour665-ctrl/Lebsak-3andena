"""Real-model Phase 01 regression suite; run with unittest, no new packages."""
import os
import sys
import json
import time
import hashlib
import socket
import subprocess
import unittest
import warnings
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from io import StringIO

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "tests/phase01"
OUT.mkdir(exist_ok=True)
BASELINE = json.loads((OUT / "baseline.json").read_text())
EVIDENCE = {"normalization": {}, "feature_parity": {}, "reference": {}, "backend": {}}


def write_evidence():
    for key, filename in {"normalization": "normalization_test_results.json", "feature_parity": "feature_parity_results.json", "reference": "reference_prediction.json", "backend": "backend_audit.json"}.items():
        (OUT / filename).write_text(json.dumps(EVIDENCE[key], indent=2, default=str), encoding="utf-8")


class NormalizationTests(unittest.TestCase):
    def test_required_variants(self):
        from src.category_normalization import normalize_category
        expected = {v: "Dress" for v in ["Dress", "dress", "DRESS", "dReSs", "DrEsS", " Dress ", "Ｄｒｅｓｓ", "\u00a0dress\u00a0"]}
        expected.update({v: "T-shirt" for v in ["T-shirt", "Tshirt", "T SHIRT", "t_shirt", "Ｔ－ＳＨＩＲＴ", "t–shirt"]})
        expected["bLaZeR"] = "Blazer"
        actual = {}
        for value, canonical in expected.items():
            with self.subTest(value=value):
                actual[value] = normalize_category(value)
                self.assertEqual(actual[value], canonical)
        EVIDENCE["normalization"]["variants"] = actual

    def test_all_canonical_labels(self):
        from src.category_normalization import load_categories, normalize_category
        labels = load_categories()
        self.assertEqual(len(labels), 118)
        self.assertIs(labels, load_categories())
        for label in labels:
            with self.subTest(label=label):
                self.assertEqual(normalize_category(label), label)

    def test_unknown_rejected(self):
        from src.category_normalization import normalize_category, UnknownCategoryError
        for value in ["unknown", "evening dress", "Jeans", "dress shirt", "", None, "!Dress!"]:
            with self.subTest(value=value):
                with self.assertRaises(UnknownCategoryError):
                    normalize_category(value)

    def test_ambiguity_and_exact_preservation(self):
        from src.category_normalization import CategoryNormalizer, AmbiguousCategoryError
        normalizer = CategoryNormalizer(["A-B", "A B"])
        self.assertEqual(normalizer.normalize("A-B"), "A-B")
        self.assertEqual(normalizer.normalize("A B"), "A B")
        with self.assertRaises(AmbiguousCategoryError) as caught:
            normalizer.normalize("a_b")
        self.assertEqual(set(caught.exception.matches), {"A-B", "A B"})
        case_collision = CategoryNormalizer(["Dress", "DRESS"])
        with self.assertRaises(AmbiguousCategoryError):
            case_collision.normalize("dress")
        EVIDENCE["normalization"]["synthetic_ambiguity_rejected"] = True

    def test_configuration_not_mutable_through_diagnostics(self):
        from src.category_normalization import load_category_lookup, normalize_category
        exact, flexible = load_category_lookup()
        exact["dress"].append("bad")
        self.assertEqual(normalize_category("dress"), "Dress")

    def test_framework_independence_and_lazy_import(self):
        code = "import json,sys; import src.services,validated_inference,app_inference; print(json.dumps({k:k in sys.modules for k in ['torch','sentence_transformers','lightgbm','pandas','fastapi','streamlit']}))"
        probe = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, check=True)
        imported = json.loads(probe.stdout)
        self.assertFalse(any(imported.values()))
        EVIDENCE["backend"]["fresh_service_imports"] = imported


class BackendIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.started = time.perf_counter()
        import numpy as np
        from PIL import Image
        from src import services
        cls.np = np
        cls.services = services
        cls.image = Image.open(ROOT / "demo/test_product.jpg").convert("RGB")
        cls.inputs = BASELINE["cases"][0]["inputs"]
        cls.result = None
        with patch.object(socket.socket, "connect", side_effect=AssertionError("Network access during local inference")):
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                cls.result = services.predict_validated_product(image=cls.image, **cls.inputs, category_confirmed=True)
        EVIDENCE["backend"]["offline_loading_network_denied"] = True
        EVIDENCE["backend"]["production_inference_warnings"] = [str(w.message) for w in caught]
        EVIDENCE["reference"]["canonical_result"] = cls.result

    @classmethod
    def tearDownClass(cls):
        EVIDENCE["backend"]["integration_class_seconds"] = time.perf_counter() - cls.started

    def assert_reference(self, result):
        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["recognition"]["suggested_type"], "Dress")
        self.assertFalse(result["recognition"]["scores_are_probabilities"])
        f = result["forecast"]
        expected = BASELINE["cases"][0]["result"]
        self.assertAlmostEqual(f["expected_demand"], 5.685413180477759, places=12)
        self.np.testing.assert_allclose(f["weekly_demand"], expected["weekly_demand"], atol=1e-12, rtol=1e-12)
        self.assertEqual(f["inventory"], expected["inventory"])
        self.assertEqual(f["feature_audit"], expected["feature_audit"])
        self.assertEqual(f["prediction_interval"], expected["prediction_interval"])
        self.assertEqual(f["similar_products"], expected["similar_products"])

    def test_reference_all_capitalizations(self):
        variants = {}
        for category in ["Dress", "dress", "DRESS", "dReSs"]:
            with self.subTest(category=category):
                result = self.services.predict_validated_product(image=self.image, **dict(self.inputs, product_type=category), category_confirmed=True)
                self.assert_reference(result)
                self.assertEqual(result["confirmed_product_type"], "Dress")
                variants[category] = result["forecast"]
        EVIDENCE["reference"]["capitalization_results"] = variants

    def test_direct_consistency_normalization(self):
        from src.product_consistency import check_product_consistency
        for category in ["Dress", "dress", "DRESS", "dReSs"]:
            with self.subTest(category=category):
                validation = check_product_consistency(self.image, self.inputs["product_name"], category, self.inputs["description"])
                self.assertTrue(validation["can_continue"])
                self.assertEqual(validation["confirmed_product_type"], "Dress")

    def test_genuine_category_conflict(self):
        result = self.services.predict_validated_product(image=self.image, **dict(self.inputs, product_type="t_shirt"), category_confirmed=True)
        self.assertEqual(result["status"], "REVIEW_REQUIRED")
        self.assertIsNone(result["forecast"])

    def test_genuine_description_conflict(self):
        result = self.services.predict_validated_product(image=self.image, **dict(self.inputs, description="A cotton T-shirt."), category_confirmed=True)
        self.assertEqual(result["status"], "REVIEW_REQUIRED")
        self.assertTrue(any("Description" in message for message in result["validation"]["warnings"]))

    def test_confirmation_and_missing_category(self):
        for category, confirmed in [("Dress", False), ("", True), (None, True), ("\u00a0", True)]:
            with self.subTest(category=category, confirmed=confirmed):
                result = self.services.predict_validated_product(image=self.image, **dict(self.inputs, product_type=category), category_confirmed=confirmed)
                self.assertEqual(result["status"], "CONFIRMATION_REQUIRED")
                self.assertIsNone(result["forecast"])

    def test_unknown_direct_and_service(self):
        from src.category_normalization import UnknownCategoryError
        from src.product_consistency import check_product_consistency
        from app_inference import predict_new_product
        for function in [self.services.predict_validated_product, predict_new_product]:
            with self.assertRaises(UnknownCategoryError):
                function(image=self.image, **dict(self.inputs, product_type="unknown"))
        with self.assertRaises(UnknownCategoryError):
            check_product_consistency(self.image, "Gown", "unknown", "Pink dress")

    def test_explicit_review_override_preserves_warning(self):
        result = self.services.predict_validated_product(image=self.image, **dict(self.inputs, product_type="t_shirt"), category_confirmed=True, review_acknowledged=True)
        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["confirmed_product_type"], "T-shirt")
        self.assertEqual(result["forecast"]["feature_audit"]["product_type_used"], "T-shirt")
        self.assertTrue(result["validation"]["warnings"])
        self.assertTrue(result["review_acknowledged"])

    def test_keyword_limitations_recorded(self):
        result = self.services.check_product_consistency(self.image, "Evening dress", "Dress", "Dress styled with a jacket.")
        self.assertEqual(result["status"], "REVIEW_REQUIRED")
        self.assertEqual(set(result["description_categories"]), {"Dress", "Jacket"})
        neutral = self.services.check_product_consistency(self.image, "Evening look", "Dress", "Pink layered ruffles.")
        self.assertTrue(neutral["notes"])
        EVIDENCE["backend"]["complementary_clothing_false_positive"] = result

    def test_input_validation(self):
        from src.input_validation import InputValidationError
        for change in [{"product_name": " "}, {"description": " "}, {"launch_date": "2026-02-30"}, {"launch_date": None}]:
            with self.subTest(change=change), self.assertRaises(InputValidationError):
                self.services.predict_validated_product(image=self.image, **dict(self.inputs, **change), category_confirmed=True)
        with self.assertRaises(InputValidationError):
            self.services.predict_validated_product(image=self.image, **self.inputs, category_confirmed="false")
        with self.assertRaises(InputValidationError):
            self.services.predict_validated_product(image=self.image, **dict(self.inputs, launch_date="1900-01-01"), category_confirmed=True)

    def test_invalid_images(self):
        from src.input_validation import load_image, InvalidImageError, ImageLimitError, MAX_IMAGE_BYTES
        from PIL import Image
        for value in [b"invalid", b"", None]:
            with self.subTest(value=value), self.assertRaises(InvalidImageError):
                load_image(value)
        with self.assertRaises(ImageLimitError):
            load_image(b"x" * (MAX_IMAGE_BYTES + 1))
        with self.assertRaises(ImageLimitError):
            load_image(Image.new("L", (5001, 5000)))

    def test_http_normalization_and_validation(self):
        from fastapi.testclient import TestClient
        import api
        client = TestClient(api.app)
        image_bytes = (ROOT / "demo/test_product.jpg").read_bytes()
        for category in ["Dress", "dress", "DRESS", "dReSs", "t_shirt"]:
            with self.subTest(category=category):
                response = client.post("/api/validate", files={"image": ("product.jpg", image_bytes, "image/jpeg")},
                    data=dict(product_name=self.inputs["product_name"], product_type=category, description=self.inputs["description"]))
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()["confirmed_product_type"], api.normalize_category(category))
                self.assertEqual(response.json()["can_continue"], category != "t_shirt")
        for variant in ["Tshirt", "T SHIRT", "t_shirt"]:
            self.assertEqual(api.normalize_category(variant), "T-shirt")
        response = client.post("/api/validate", files={"image": ("product.jpg", image_bytes)}, data=dict(product_name="Dress", product_type="unknown", description="Dress"))
        self.assertEqual(response.status_code, 422)
        self.assertEqual(response.json()["detail"]["received_category"], "unknown")
        from src.category_normalization import AmbiguousCategoryError
        with patch.object(api.services, "check_product_consistency", side_effect=AmbiguousCategoryError("a_b", "Ambiguous product category.", ("A-B", "A B"))):
            response = client.post("/api/validate", files={"image": ("product.jpg", image_bytes)}, data=dict(product_name="Dress", product_type="a_b", description="Dress"))
            self.assertEqual(response.status_code, 422)
            self.assertEqual(response.json()["detail"]["possible_categories"], ["A-B", "A B"])

    def test_http_forecast_recognition_and_errors(self):
        from fastapi.testclient import TestClient
        from src.input_validation import MAX_IMAGE_BYTES
        import api
        client = TestClient(api.app)
        payload = (ROOT / "demo/test_product.jpg").read_bytes()
        def post(data):
            return client.post("/api/forecast", files={"image": ("image.jpg", payload, "image/jpeg")}, data=data)
        response = post(dict(self.inputs, product_type="dReSs", category_confirmed="true"))
        self.assertEqual(response.status_code, 200)
        self.assert_reference(response.json())
        self.assertEqual(post(self.inputs).json()["status"], "CONFIRMATION_REQUIRED")
        self.assertEqual(post(dict(self.inputs, product_type="", category_confirmed="true")).json()["status"], "CONFIRMATION_REQUIRED")
        self.assertEqual(post(dict(self.inputs, product_type="unknown")).status_code, 422)
        self.assertEqual(post(dict(self.inputs, description="t-shirt", category_confirmed="true")).json()["status"], "REVIEW_REQUIRED")
        response = client.post("/api/recognize", files={"image": ("image.jpg", payload)})
        self.assertEqual(response.json()["suggested_type"], "Dress")
        self.assertEqual(client.get("/api/health").status_code, 200)
        self.assertEqual(client.get("/api/categories").json()["total"], 118)
        self.assertEqual(client.post("/api/recognize", files={"image": ("bad.jpg", b"invalid")}).status_code, 400)
        self.assertEqual(client.post("/api/recognize", files={"image": ("big.jpg", b"x"*(MAX_IMAGE_BYTES+1))}).status_code, 413)

    def test_feature_input_parity_all_models_and_two_inputs(self):
        from src.resources import get_forecast_resources
        from src.prediction_inputs import predict_model, prepare_prediction_input
        from app_inference import predict_new_product
        from scipy import sparse
        r = get_forecast_resources()
        self.assertEqual(len(r.RAW_FEATURES), 437)
        self.assertEqual(len(r.transformed_names), 594)
        for index, case in enumerate(BASELINE["cases"]):
            frames = []
            original = r.preprocessor.transform
            def capture(frame):
                frames.append(frame.copy())
                return original(frame)
            with patch.object(r.preprocessor, "transform", side_effect=capture):
                with warnings.catch_warnings(record=True) as production_warnings:
                    warnings.simplefilter("always")
                    fresh = predict_new_product(image=self.image, **case["inputs"])
            x = original(frames[0])
            old_x = self.np.load(OUT / f"baseline_transformed_{index}.npy")
            self.np.testing.assert_array_equal(x, old_x)
            self.assertEqual(list(frames[0].columns), list(r.RAW_FEATURES))
            models = {"total": r.regression_model, **r.weekly_models}
            details = {}
            for key, model in models.items():
                with self.subTest(case=index, model=key):
                    self.assertEqual(model.feature_name_, [f"Column_{i}" for i in range(594)])
                    before_names = list(model.feature_name_)
                    named = prepare_prediction_input(x, model, r.transformed_names)
                    self.np.testing.assert_array_equal(named.to_numpy(), old_x)
                    with warnings.catch_warnings(record=True) as caught:
                        warnings.simplefilter("always")
                        prediction = predict_model(x, model, r.transformed_names)
                        sparse_prediction = predict_model(sparse.csr_matrix(x), model, r.transformed_names)
                    self.assertFalse(caught)
                    self.np.testing.assert_array_equal(prediction, case["raw_model_predictions"][key])
                    self.np.testing.assert_array_equal(sparse_prediction, prediction)
                    self.assertEqual(before_names, model.feature_name_)
                    details[key] = {"before": case["raw_model_predictions"][key], "after_dense": prediction.tolist(), "after_sparse": sparse_prediction.tolist(), "exact_parity": True, "feature_count": model.n_features_in_, "model_names": model.feature_name_, "warnings": []}
            self.assertFalse(any("feature names" in str(w.message) for w in production_warnings))
            self.assertEqual(fresh["weekly_demand"], case["result"]["weekly_demand"])
            self.assertEqual(fresh["expected_demand"], case["result"]["expected_demand"])
            self.assertEqual(fresh["similar_products"], case["result"]["similar_products"])
            EVIDENCE["feature_parity"][str(index)] = {"inputs": case["inputs"], "transformed_exact_parity": True, "models": details, "production_warnings": [str(w.message) for w in production_warnings]}

    def test_schema_failure_is_safe(self):
        import pandas as pd
        from scipy import sparse
        from src.resources import get_forecast_resources
        from src.prediction_inputs import transform_features, prepare_prediction_input, FeatureSchemaError, verify_training_schema
        from types import SimpleNamespace
        r = get_forecast_resources()
        frame = pd.read_json(StringIO((OUT / "baseline_raw_0.json").read_text()), orient="split")
        with self.assertRaises(FeatureSchemaError):
            transform_features(frame[frame.columns[::-1]], r)
        with self.assertRaises(FeatureSchemaError):
            verify_training_schema(r.preprocessor, list(r.RAW_FEATURES)[::-1])
        with self.assertRaises(FeatureSchemaError):
            prepare_prediction_input(self.np.zeros((1, 593)), r.regression_model, r.transformed_names)
        with self.assertRaises(FeatureSchemaError):
            prepare_prediction_input(self.np.zeros((1, 594)), r.regression_model, r.transformed_names[::-1])
        wrong = SimpleNamespace(n_features_in_=594, feature_name_=["bad"]*594)
        with self.assertRaises(FeatureSchemaError):
            prepare_prediction_input(self.np.zeros((1, 594)), wrong, r.transformed_names)
        with self.assertRaises(FeatureSchemaError):
            prepare_prediction_input(self.np.full((1,594), self.np.nan), r.regression_model, r.transformed_names)
        big_sparse = sparse.csr_matrix((100000, 594), dtype=float)
        with patch.object(sparse.csr_matrix, "toarray", side_effect=AssertionError("Densification")):
            self.assertIs(prepare_prediction_input(big_sparse, r.regression_model, r.transformed_names), big_sparse)

    def test_shared_resources_and_mmap(self):
        from src.resources import get_forecast_resources
        from src.encoder_adapter import load_image_encoder, load_text_encoder
        from src.product_recognition import load_classifier
        import app_inference
        import importlib
        from src import encoder_adapter
        self.assertIs(importlib.import_module("encoder_adapter"), encoder_adapter)
        resources = get_forecast_resources()
        for function in [get_forecast_resources, load_image_encoder, load_text_encoder, load_classifier]:
            with ThreadPoolExecutor(max_workers=3) as executor:
                loaded = list(executor.map(lambda _: function(), range(3)))
            self.assertTrue(all(item is loaded[0] for item in loaded))
            self.assertEqual(function.cache_info().misses, 1)
        self.assertIs(app_inference.regression_model, resources.regression_model)
        self.assertTrue(isinstance(resources.image_embeddings, self.np.memmap))
        self.assertTrue(isinstance(resources.text_embeddings, self.np.memmap))
        self.assertFalse(resources.image_embeddings.flags.writeable)
        self.assertEqual(str(load_image_encoder().device), "cpu")
        self.assertEqual(str(load_text_encoder().device), "cpu")
        EVIDENCE["backend"]["resource_cache_info"] = {f.__name__: f.cache_info()._asdict() for f in [get_forecast_resources, load_image_encoder, load_text_encoder, load_classifier]}

    def test_one_image_encoding_per_validated_forecast(self):
        from src import encoder_adapter
        original = encoder_adapter.encode_image
        with patch.object(encoder_adapter, "encode_image", wraps=original) as encode:
            result = self.services.predict_validated_product(image=self.image, **self.inputs, category_confirmed=True)
        self.assert_reference(result)
        self.assertEqual(encode.call_count, 1)

    def test_concurrent_real_forecasts_are_isolated(self):
        def run(case):
            return self.services.predict_validated_product(image=self.image, **case["inputs"], category_confirmed=True)
        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(run, BASELINE["cases"]))
        for result, case in zip(results, BASELINE["cases"]):
            self.assertEqual(result["status"], "SUCCESS")
            self.assertEqual(result["forecast"]["expected_demand"], case["result"]["expected_demand"])
            self.assertEqual(result["prepared_text"], ". ".join([case["inputs"]["product_name"], case["inputs"]["product_type"], case["inputs"]["description"]]))
        self.assertIsNot(results[0]["forecast"], results[1]["forecast"])

    def test_confirmation_gate_keeps_forecast_resources_unloaded(self):
        code = "from PIL import Image; from src.services import predict_validated_product; from src.resources import get_forecast_resources; from src.encoder_adapter import load_text_encoder; r=predict_validated_product(Image.open('demo/test_product.jpg'),'Gown','Dress','Pink dress','2026-12-13'); assert r['status']=='CONFIRMATION_REQUIRED'; assert get_forecast_resources.cache_info().misses==0; assert load_text_encoder.cache_info().misses==0; print('recognition_only_ok')"
        probe = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, check=True)
        self.assertIn("recognition_only_ok", probe.stdout)
        EVIDENCE["backend"]["recognition_does_not_load_forecasters_or_text_encoder"] = True

    def test_concurrent_first_resource_load(self):
        from src.runtime import shared_resource
        count = []
        @shared_resource
        def resource():
            time.sleep(.03)
            count.append(1)
            return object()
        with ThreadPoolExecutor(max_workers=4) as executor:
            loaded = list(executor.map(lambda _: resource(), range(4)))
        self.assertEqual(len(count), 1)
        self.assertTrue(all(value is loaded[0] for value in loaded))

    def test_shared_lock_serializes_calls(self):
        from src.runtime import serialized, INFERENCE_LOCK
        import api
        self.assertIs(api.INFERENCE_LOCK, INFERENCE_LOCK)
        active = []
        overlaps = []
        @serialized
        def work():
            if active:
                overlaps.append(True)
            active.append(1)
            time.sleep(.02)
            active.pop()
        with ThreadPoolExecutor(max_workers=3) as executor:
            list(executor.map(lambda _: work(), range(3)))
        self.assertFalse(overlaps)

    def test_local_artifact_failures_do_not_download(self):
        from src import encoder_adapter as adapter
        from src.selected_image_encoder import TrendPilotImageEncoder
        with patch.object(adapter, "WEIGHTS", ROOT / "tests/nonexistent_weights"):
            # Exercise the uncached loader without disturbing the real shared cache.
            with self.assertRaises(FileNotFoundError):
                adapter.load_text_encoder.__wrapped__.__wrapped__()
        with patch("src.selected_image_encoder.torch.load", side_effect=AssertionError("Checkpoint should be checked before load")):
            config = ROOT / "artifacts/selected_image_encoder_config.json"
            original = Path.is_file
            def missing_checkpoint(path):
                return False if path.suffix == ".pth" else original(path)
            with patch.object(Path, "is_file", missing_checkpoint), self.assertRaises(FileNotFoundError):
                TrendPilotImageEncoder(config, device="cpu")

    def test_result_accessors_do_not_rerun_or_share_mutable_data(self):
        with patch("src.forecasting.predict_new_product", side_effect=AssertionError("Unexpected rerun")):
            history = self.services.historical_results(self.result)
            inventory = self.services.inventory_results(self.result)
        history["image"][0]["article_id"] = "changed"
        inventory["recommended_stock"] = -1
        self.assertNotEqual(self.result["forecast"]["similar_products"]["image"][0]["article_id"], "changed")
        self.assertEqual(self.result["forecast"]["inventory"]["recommended_stock"], 143)
        from src.input_validation import InputValidationError
        with self.assertRaises(InputValidationError):
            self.services.historical_results({"status": "CONFIRMATION_REQUIRED", "forecast": None})

    def test_metadata_matches_article_ids(self):
        rows = self.services.historical_metadata(["0708233001", "0653647001"])
        self.assertEqual({r["article_id"] for r in rows}, {"0708233001", "0653647001"})
        self.assertTrue(all(r["prod_name"] for r in rows))
        self.assertEqual(self.services.historical_metadata([]), [])

    def test_inventory_uncertainty_and_provenance(self):
        from src.inventory import recommend_inventory
        f = self.result["forecast"]
        self.assertTrue(f["uncertainty"]["interval_width_exceeds_point_estimate"])
        self.assertFalse(f["uncertainty"]["formal_coverage_guarantee"])
        self.assertFalse(f["uncertainty"]["inventory_economically_optimized"])
        self.assertEqual(set(f["model_provenance"]["weekly_model_types"].values()), {"LGBMRegressor"})
        for policy, expected in [("Conservative",6),("Balanced",143),("High Availability",279)]:
            self.assertEqual(recommend_inventory(f["expected_demand"], f["prediction_interval"]["upper"], policy)["recommended_stock"], expected)

    def test_original_artifacts_unchanged(self):
        current = {}
        for path in sorted((ROOT / "artifacts").rglob("*")):
            if path.is_file():
                with path.open("rb") as stream:
                    current[str(path.relative_to(ROOT)).replace("\\", "/")] = hashlib.file_digest(stream, "sha256").hexdigest()
        self.assertEqual(current, BASELINE["artifact_sha256"])
        self.assertEqual(hashlib.sha256((ROOT/"TrendPilot_V4.html").read_bytes()).hexdigest(), BASELINE["original_source_sha256"]["TrendPilot_V4.html"])
        EVIDENCE["backend"]["artifact_hashes_unchanged"] = True
        EVIDENCE["backend"]["artifact_count"] = len(current)

    def test_no_production_feature_name_warning(self):
        self.assertFalse(any("feature names" in message for message in EVIDENCE["backend"]["production_inference_warnings"]))


class StreamlitTests(unittest.TestCase):
    def test_startup_and_empty_input(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT / "app.py")).run(timeout=30)
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(len(app.checkbox), 2)
        self.assertTrue(all(not box.value for box in app.checkbox))
        app.button[0].click().run()
        self.assertIn("Please upload a product image.", [error.value for error in app.error])
        EVIDENCE["backend"]["streamlit_smoke"] = {"startup_exceptions": 0, "confirmation_controls": 2, "empty_upload_rejected": True}


class EvidenceResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.successful = []
    def addSuccess(self, test):
        self.successful.append(test.id())
        super().addSuccess(test)
    def stopTestRun(self):
        write_evidence()
        summary = {"tests_run": self.testsRun, "passed": len(self.successful), "failures": len(self.failures), "errors": len(self.errors), "skipped": len(self.skipped), "successful_tests": self.successful,
                   "failure_details": [(str(test), details) for test, details in self.failures + self.errors], "historical_19_tests": "Recorded prior CSV results; original runnable code unavailable. Not counted as rerun tests.", "scope": "unittest counts test methods; parameterized subcases and five-model parity probes are included within these methods"}
        (OUT/"test_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        super().stopTestRun()


if __name__ == "__main__":
    started = time.perf_counter()
    suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    result = unittest.TextTestRunner(verbosity=2, resultclass=EvidenceResult).run(suite)
    summary = json.loads((OUT/"test_summary.json").read_text())
    summary["suite_seconds"] = time.perf_counter() - started
    (OUT/"test_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    sys.exit(0 if result.wasSuccessful() else 1)
