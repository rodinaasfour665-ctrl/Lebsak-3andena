"""One shared mmap pair for forecasting and independent retrieval. No models."""
from types import SimpleNamespace
from src.runtime import ART,shared_resource

@shared_resource
def get_aligned_embeddings():
    import numpy as np
    image=np.load(ART/'aligned_image_embeddings.npy',mmap_mode='r')
    text=np.load(ART/'aligned_text_embeddings.npy',mmap_mode='r')
    if image.shape!=(105542,1280) or text.shape!=(105542,384):raise ValueError('Unexpected aligned embedding dimensions')
    return SimpleNamespace(image_embeddings=image,text_embeddings=text)
