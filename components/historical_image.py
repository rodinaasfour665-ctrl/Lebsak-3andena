"""One lazy article-matched photograph renderer shared by historical views."""
import streamlit as st
from functools import lru_cache
from pathlib import Path
from html import escape
import base64
from src.historical_images import resolve_thumbnail

@lru_cache(maxsize=128)
def _public_image_uri(path,modified,size):
    mime={'.webp':'image/webp','.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg'}[Path(path).suffix.lower()]
    return 'data:'+mime+';base64,'+base64.b64encode(Path(path).read_bytes()).decode('ascii')

def historical_image(article_id,caption=True,width='stretch'):
    path=resolve_thumbnail(article_id)
    if path:
        try:
            info=path.stat();uri=_public_image_uri(str(path),info.st_mtime_ns,info.st_size)
            st.html('<img class="historical-article-image" loading="lazy" decoding="async" src="'+uri+'" alt="Historical article '+escape(str(article_id))+'">')
            if caption:st.caption('Historical article '+str(article_id))
        except (OSError,ValueError):st.caption('Photograph unavailable · article '+str(article_id))
    else:
        st.html('<div class="historical-photo-missing">Photograph unavailable</div>')
        if caption:st.caption('Historical article '+str(article_id))
