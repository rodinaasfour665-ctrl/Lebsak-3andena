"""Reuse only this session's compatible query representations."""
from src import services

def run_search(state,method,source_key,*,historical_id=None,use_catalog_text=True,category='',color='',images_only=False):
    from src.similarity import historical_query,semantic_text
    image=None;text=None
    if source_key.startswith('historical:') and not historical_id:raise ValueError('Enter the exact historical article ID')
    if historical_id:
        query=historical_query(historical_id)
        image=query['image_vector'] if method!='text' else None
        if use_catalog_text and method!='image':text=query['text_vector']
    elif method!='text':
        if not state.image_bytes:raise ValueError('Upload or select a product photograph for this mode')
        if state.features is None:state.features=services.image_features(state.image_bytes)
        image=services._vector(state.image_bytes,state.features)
    if method!='image' and text is None:
        if state.text_vector is None:state.text_vector=semantic_text(state.text)
        text=state.text_vector
    result=services.search_similar_products(method=method,image_vector=image,text_vector=text,
        exclude_article_id=historical_id,category=category,color=color,images_only=images_only)
    state.results=result
    state.completed_fingerprint=state.fingerprint(method,source_key,category,color,images_only)
    return result
