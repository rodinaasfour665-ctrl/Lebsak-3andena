"""Unrestricted standalone cosine retrieval; never recompute forecast evidence."""
import numpy as np
from functools import lru_cache
from src.runtime import serialized
from src import catalog
from src.retrieval_resources import get_aligned_embeddings

@lru_cache(maxsize=1)
def _population():
    frame=catalog._catalog().sort_values('embedding_index',kind='stable').reset_index(drop=True)
    if not np.array_equal(frame.embedding_index.to_numpy(),np.arange(len(frame))):raise ValueError('Catalog/embedding alignment is invalid')
    return frame

def checked_vector(value,dimension):
    vector=np.asarray(value,dtype=np.float32)
    if vector.shape!=(dimension,) or not np.isfinite(vector).all() or not np.isclose(np.linalg.norm(vector),1,atol=1e-4):raise ValueError('Invalid normalized query representation')
    return vector

@serialized
def semantic_text(text):
    from src.encoder_adapter import load_text_encoder,clean_text
    cleaned=clean_text(text)
    if not cleaned:raise ValueError('Enter a meaningful text query')
    if len(cleaned)>10000:raise ValueError('Text query exceeds 10,000 characters')
    vector=load_text_encoder().encode(cleaned,convert_to_numpy=True,normalize_embeddings=True,show_progress_bar=False)
    return checked_vector(vector,384)

def historical_query(article_id):
    rows=catalog.records([article_id])
    if not rows:raise ValueError('Unknown historical article ID')
    record=rows[0];index=int(record['embedding_index']);arrays=get_aligned_embeddings()
    return {'record':record,'image_vector':arrays.image_embeddings[index] if record['has_image'] else None,
            'text_vector':arrays.text_embeddings[index] if record['has_text'] else None}

@serialized
def search(*,method,image_vector=None,text_vector=None,exclude_article_id=None,category='',color='',images_only=False,k=36):
    if method not in {'image','text','multimodal'}:raise ValueError('Unknown retrieval method')
    if not isinstance(k,int) or not 1<=k<=120:raise ValueError('Retrieve between 1 and 120 matches')
    if method in {'image','multimodal'} and image_vector is None:raise ValueError('This mode requires an available image representation')
    if method in {'text','multimodal'} and text_vector is None:raise ValueError('This mode requires a text representation')
    qi=checked_vector(image_vector,1280) if image_vector is not None else None
    qt=checked_vector(text_vector,384) if text_vector is not None else None
    frame=_population();arrays=get_aligned_embeddings();count=len(frame)
    scores=np.full(count,-np.inf,dtype=np.float32)
    for start in range(0,count,8192):
        stop=min(count,start+8192);section=frame.iloc[start:stop]
        im=section.has_image.to_numpy(bool);tm=section.has_text.to_numpy(bool)
        image=arrays.image_embeddings[start:stop]@qi if qi is not None and method!='text' else None
        text=arrays.text_embeddings[start:stop]@qt if qt is not None and method!='image' else None
        if method=='image':scores[start:stop]=np.where(im,image,-np.inf)
        elif method=='text':scores[start:stop]=np.where(tm,text,-np.inf)
        else:
            weight=im.astype(np.float32)+tm.astype(np.float32)
            scores[start:stop]=np.divide(image*im+text*tm,weight,out=np.full(stop-start,-np.inf,dtype=np.float32),where=weight>0)
    if exclude_article_id is not None:scores[frame.article_id.eq(str(exclude_article_id)).to_numpy()]=-np.inf
    if category:scores[~frame.product_type_name.eq(category).to_numpy()]=-np.inf
    if color:scores[~frame.colour_group_name.eq(color).to_numpy()]=-np.inf
    if images_only:
        from src.historical_images import available_article_ids
        scores[~frame.article_id.isin(available_article_ids()).to_numpy()]=-np.inf
    eligible=np.flatnonzero(np.isfinite(scores));order=np.lexsort((eligible,-scores[eligible]))[:k];indices=eligible[order]
    rows=frame.iloc[indices].to_dict('records');sales=catalog.sales_for([row['article_id'] for row in rows])
    for rank,(row,index) in enumerate(zip(rows,indices),1):
        row.update(similarity=float(scores[index]),rank=rank,demand_4w=sales.get(row['article_id'],{}).get('demand_4w'))
    return {'context':'standalone_unrestricted_catalog','method':method,'excluded_article_id':exclude_article_id,
            'candidate_count':int(len(eligible)),'records':rows,
            'methodology':'Cosine similarity; multimodal averages available raw image/text scores. Equal-score standalone ties use aligned catalog order. No temporal forecast eligibility restrictions. Scores are not probabilities.'}
