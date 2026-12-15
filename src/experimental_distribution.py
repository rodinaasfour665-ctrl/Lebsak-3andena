"""Opt-in Grouped Scaled research distribution; never default uncertainty."""
import hashlib
import json
from types import SimpleNamespace
import numpy as np
from src.runtime import ROOT, shared_resource

PACKAGE = ROOT / "updates/TrendPilot_Section7_Update/TrendPilot_Section7_Update"
WARNING = ("Experimental decision-support simulation. Historical backtesting showed promising results, "
           "but retrospective evaluation did not satisfy all acceptance criteria. Stockout risk may be "
           "underestimated. Results should not be treated as guaranteed purchase recommendations.")


def verify_manifest(package=PACKAGE):
    manifest = json.loads((package / "SHA256_MANIFEST.json").read_text(encoding="utf-8"))
    for entry in manifest:
        path = (package / entry["file"]).resolve()
        if not path.is_relative_to(package.resolve()):
            raise ValueError("Unsafe scientific manifest path")
        if path.stat().st_size != entry["bytes"] or hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
            raise ValueError(f"Scientific package integrity failed: {entry['file']}")
    return len(manifest)


def validate_config(config, model):
    expected = {"schema_version":1,"forecast_model":"LGBM_01","forecast_model_class":"LGBMRegressor","target_scale":"Log",
        "model_features":594,"scale_floor":10.0,"group_edges":[10,30,100],
        "group_assignment":"searchsorted_side_left","minimum_group_size":100,
        "calibration_products":5525,"quantile_method":"inverted_cdf",
        "demand_rounding":"clip_zero_then_floor_plus_half","interval_quantiles":[.05,.95],
        "nominal_interval_level":90,"production_approval":False,"experimental_opt_in_required":True}
    if any(config.get(key) != value for key,value in expected.items()):
        raise ValueError("Unsupported experimental calibration configuration")
    actual = hashlib.sha256(model.booster_.model_to_string().encode("utf-8")).hexdigest()
    if actual != config["booster_text_sha256"] or model.n_features_in_ != 594 or type(model).__name__ != config["forecast_model_class"]:
        raise ValueError(f"Experimental model incompatibility: booster SHA256 {actual}; expected {config['booster_text_sha256']}")


def validate_residuals(values, key):
    if values.ndim != 1 or not len(values) or values.dtype.kind not in "fi" or not np.isfinite(values).all() or (np.diff(values) < 0).any():
        raise ValueError(f"Invalid residual array: {key}")


@shared_resource
def load_candidate():
    verify_manifest()
    config = json.loads((PACKAGE / "candidate_artifacts/grouped_scaled_candidate_config.json").read_text(encoding="utf-8"))
    from src.resources import get_forecast_resources
    validate_config(config, get_forecast_resources().regression_model)
    arrays = {}
    with np.load(PACKAGE / "candidate_artifacts" / config["residual_artifact"], allow_pickle=False) as archive:
        for key in archive.files:
            values = archive[key]
            validate_residuals(values, key)
            values.setflags(write=False)
            arrays[key] = values
    if len(arrays[config["global_fallback_key"]]) != config["calibration_products"]:
        raise ValueError("Global calibration sample count mismatch")
    for name,key in config["group_sample_keys"].items():
        if key in arrays and len(arrays[key]) != config["group_counts"][name]:
            raise ValueError(f"Calibration group count mismatch: {name}")
    return SimpleNamespace(config=config, arrays=arrays)


def reconstruct(prediction, config, arrays):
    if isinstance(prediction, bool) or not np.isfinite(prediction) or prediction < 0:
        raise ValueError("Point demand must be finite and nonnegative")
    group = int(np.searchsorted(config["group_edges"], prediction, side="left"))
    name = config["group_names"][group]
    key = config["group_sample_keys"][name]
    fallback = key not in arrays or len(arrays[key]) < config["minimum_group_size"]
    residuals = arrays[config["global_fallback_key"]] if fallback else arrays[key]
    samples = np.floor(np.maximum(prediction + max(prediction, config["scale_floor"]) * residuals, 0) + .5)
    if not np.isfinite(samples).all():
        raise ValueError("Demand reconstruction overflow")
    return samples, {"group":name,"fallback_used":fallback,"sample_count":len(samples)}


def quantile(samples, probability):
    if not np.isfinite(probability) or not 0 <= probability <= 1:
        raise ValueError("Invalid quantile probability")
    return int(np.quantile(samples, probability, method="inverted_cdf"))


def demand_distribution(prediction, *, experimental_opt_in=False):
    if experimental_opt_in is not True:
        raise ValueError("Explicit experimental opt-in is required")
    candidate = load_candidate()
    samples, info = reconstruct(prediction, candidate.config, candidate.arrays)
    return samples, {**info,"point_forecast":prediction,"experimental":True,"production_approval":False,
        "prediction_interval":[quantile(samples,.05),quantile(samples,.95)],"warning":WARNING,
        "independent_external_validation":False,"risk_reliability":"Standard scenario estimated stockout 43.4717% versus observed 64.7416% (about 21.27 percentage points underestimated)."}
