import numpy as np
import pandas as pd
from src.input_validation import InputValidationError
METHODS = ["image", "text", "multimodal"]
def retrieve_batch(qi, qt, ci, ct, qim, qtm, cim, ctm, k=10):
    image, text = qi @ ci.T, qt @ ct.T
    mi = np.asarray(qim, dtype=bool)[:, None] & np.asarray(cim, dtype=bool)[None, :]
    mt = np.asarray(qtm, dtype=bool)[:, None] & np.asarray(ctm, dtype=bool)[None, :]
    weights = mi.astype("float32") + mt.astype("float32")
    multi = np.divide(image*mi + text*mt, weights, out=np.full_like(image, -np.inf), where=weights > 0)
    scores = {"image": np.where(mi, image, -np.inf), "text": np.where(mt, text, -np.inf), "multimodal": multi}
    results = {}
    for method, matrix in scores.items():
        n = min(k, matrix.shape[1])
        if n == 0:
            results[method] = [(np.array([], dtype=int), np.array([])) for _ in matrix]
            continue
        indices = np.argpartition(-matrix, n-1, axis=1)[:, :n]
        values = np.take_along_axis(matrix, indices, axis=1)
        order = np.argsort(-values, axis=1)
        indices = np.take_along_axis(indices, order, axis=1)
        values = np.take_along_axis(values, order, axis=1)
        results[method] = [(i[np.isfinite(v)], v[np.isfinite(v)]) for i, v in zip(indices, values)]
    return results
def calendar_features(date):
    date = pd.Timestamp(date)
    month = date.month
    return {
        "launch_month": month, "launch_week": int(date.isocalendar().week),
        "launch_quarter": date.quarter, "season": (month % 12) // 3,
        "month_sin": np.sin(2*np.pi*(month-1)/12), "month_cos": np.cos(2*np.pi*(month-1)/12)
    }
def analog_features(rows, method):
    d, s = rows["demand_4w"], rows["similarity"]
    w = s.clip(lower=0)

    result = {
        "neighbor_count": len(rows), "demand_mean": d.mean(),
        "demand_median": d.median(), "demand_std": d.std(ddof=0),
        "demand_min": d.min(), "demand_max": d.max(),
        "demand_weighted": np.average(d, weights=w) if w.sum() > 0 else d.mean(),
        "mean_similarity": s.mean(), "max_similarity": s.max(),
        "growth_mean": rows["growth"].mean(), "peak_week_mean": rows["peak_week"].mean()
    }

    for i in range(1, 5):
        result[f"week{i}_mean"] = rows[f"demand_w{i}"].mean()
    return {f"{method}_{key}": value for key, value in result.items()}

def build_new_product_features(image_vector, text_vector, has_image, has_text, launch_date,
                               category, profiles, aligned_image, aligned_text, training_cutoff, k=10):

    cutoff = min(pd.Timestamp(launch_date), pd.Timestamp(training_cutoff))
    history = profiles[profiles["split"].eq("train") & (profiles["available_at"] <= cutoff)]
    if history.empty:
        raise InputValidationError("No eligible historical analogs are available for this launch date.")
    ci = history["embedding_index"].to_numpy(int)

    results = retrieve_batch(np.asarray(image_vector).reshape(1, -1), np.asarray(text_vector).reshape(1, -1),
                             aligned_image[ci], aligned_text[ci], [has_image], [has_text],
                             history["has_image"], history["has_text"], k)
    features = calendar_features(launch_date)
    features.update({"has_image": has_image, "has_text": has_text, "product_type_name": category})
    neighbors = {}
    for method in METHODS:
        indices, scores = results[method][0]
        rows = history.iloc[indices].copy()
        rows["similarity"] = scores

        features.update(analog_features(rows, method))
        neighbors[method] = rows

    return features, neighbors
