"""Read-only public catalog. No encoders, embeddings or forecasting resources."""
from functools import lru_cache
from pathlib import Path
import pandas as pd

ART = Path(__file__).resolve().parents[1] / 'artifacts'
FIELDS = ['article_id','prod_name','product_type_name','colour_group_name','detail_desc',
          'graphical_appearance_name','department_name','introduction_week','embedding_index','has_image','has_text']

@lru_cache(maxsize=1)
def _catalog():
    frame = pd.read_parquet(ART/'multimodal_catalog.parquet', columns=FIELDS).fillna('')
    frame['article_id'] = frame.article_id.astype(str)
    return frame

def options():
    frame = _catalog()
    return {key: sorted(frame[key].astype(str).unique().tolist()) for key in
            ['product_type_name','colour_group_name']}

def browse(search='', category='', color='', sort='Article ID', page=1, page_size=12, images_only=False):
    if page_size not in (12,24):
        raise ValueError('Page size must be 12 or 24')
    frame = _catalog()
    mask = pd.Series(True, index=frame.index)
    if search.strip():
        needle = search.strip().casefold()
        mask &= (frame.prod_name.str.casefold().str.contains(needle,regex=False) |
                 frame.product_type_name.str.casefold().str.contains(needle,regex=False))
    if category: mask &= frame.product_type_name.eq(category)
    if color: mask &= frame.colour_group_name.eq(color)
    if images_only:
        from src.historical_images import available_article_ids
        mask &= frame.article_id.isin(available_article_ids())
    order = {'Article ID':'article_id','Name':'prod_name','Category':'product_type_name'}
    if sort not in order: raise ValueError('Unsupported sort')
    filtered = frame.loc[mask].sort_values([order[sort]] + ([] if sort=='Article ID' else ['article_id']),kind='stable')
    total = len(filtered)
    pages = max(1,(total+page_size-1)//page_size)
    page = min(max(1,int(page)), pages)
    records = filtered.iloc[(page-1)*page_size:page*page_size].to_dict('records')
    return dict(total=total,pages=pages,page=page,records=records)

def detail(article_id):
    rows = _catalog().loc[lambda f:f.article_id.eq(str(article_id))]
    if rows.empty: raise ValueError('Unknown historical article')
    result = rows.iloc[0].to_dict()
    sales = pd.read_parquet(ART/'product_demand_profiles.parquet',
        filters=[('article_id','==',str(article_id))])
    result['sales'] = sales.to_dict('records')
    from src.historical_images import resolve_thumbnail
    result['image_path'] = resolve_thumbnail(article_id)
    return result

def records(article_ids):
    """Detached public metadata in caller order; never reorder recorded evidence."""
    ids=[str(value) for value in article_ids]
    rows=_catalog().loc[lambda frame:frame.article_id.isin(ids)]
    mapping={row['article_id']:row for row in rows.to_dict('records')}
    return [mapping[aid] for aid in ids if aid in mapping]

def sales_for(article_ids):
    ids=list(dict.fromkeys(str(aid) for aid in article_ids))
    if not ids:return {}
    columns=['article_id','demand_4w','demand_w1','demand_w2','demand_w3','demand_w4']
    frame=pd.read_parquet(ART/'product_demand_profiles.parquet',columns=columns,filters=[('article_id','in',ids)])
    return {row['article_id']:row for row in frame.to_dict('records')}
