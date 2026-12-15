import numpy as np

def unit_rows(x):
    x = np.asarray(x, dtype=np.float32)
    norms = np.linalg.norm(x, axis=1, keepdims=True)
    return np.divide(x, norms, out=np.zeros_like(x), where=norms > 1e-12)

def fuse_batch(image, text, has_image, has_text, image_pca=None, text_pca=None):
    image = np.asarray(image, dtype=np.float32)
    text = np.asarray(text, dtype=np.float32)
    hi, ht = np.asarray(has_image, dtype=bool), np.asarray(has_text, dtype=bool)
    assert image.ndim == text.ndim == 2 and len(image) == len(text) == len(hi) == len(ht)
    def block(x, available, pca):
        dim = x.shape[1] if pca is None else pca.n_components_
        out = np.zeros((len(x), dim), dtype=np.float32)
        if available.any():
            present = unit_rows(x[available])
            if pca is not None:
                present = pca.transform(present)
            out[available] = unit_rows(present)
        return out
    return unit_rows(np.concatenate([block(image, hi, image_pca), block(text, ht, text_pca)], axis=1))
