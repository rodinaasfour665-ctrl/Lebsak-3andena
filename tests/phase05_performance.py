"""Fresh-process actual timings, no changes to scientific calculations."""
import sys,time,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from runtime_metrics import memory_snapshot
started=time.perf_counter()
from src import catalog,similarity,services
from src.historical_images import resolve_thumbnail,image_manifest
imports=time.perf_counter()-started
start=time.perf_counter();page=catalog.browse(images_only=True);gallery=time.perf_counter()-start
start=time.perf_counter();paths=[resolve_thumbnail(row['article_id']) for row in page['records']];visible=time.perf_counter()-start
start=time.perf_counter();catalog.browse('dress',category='Dress',color='Pink',images_only=True);filtered=time.perf_counter()-start
query=similarity.historical_query('0108775015');times={}
for method in ['image','text','multimodal']:
    start=time.perf_counter();result=similarity.search(method=method,image_vector=query['image_vector'],text_vector=query['text_vector'],exclude_article_id='0108775015');times[method]=time.perf_counter()-start
from src.resources import get_forecast_resources
before={'torch_loaded':'torch' in sys.modules,'transformers_loaded':'transformers' in sys.modules,'forecast_resource_loads':get_forecast_resources.cache_info().misses,'memory':memory_snapshot()}
start=time.perf_counter();features=services.image_features(Path('demo/test_product.jpg').read_bytes());image_encode=time.perf_counter()-start
start=time.perf_counter();text=similarity.semantic_text('pink floor-length evening dress with layered ruffles');text_encode=time.perf_counter()-start
start=time.perf_counter();similarity.search(method='multimodal',image_vector=features.vector,text_vector=text);uploaded=time.perf_counter()-start
out={'import_seconds':imports,'first_gallery_query_seconds':gallery,'visible_12_path_lookup_seconds':visible,'filtered_gallery_seconds':filtered,
     'visible_images':len(paths),'visible_thumbnail_bytes':sum(path.stat().st_size for path in paths if path),'historical_retrieval_seconds':times,
     'historical_browsing_resource_state':before,'first_image_resource_and_encode_seconds':image_encode,'first_text_resource_and_encode_seconds':text_encode,
     'uploaded_multimodal_search_seconds':uploaded,'final_forecast_resource_loads':get_forecast_resources.cache_info().misses,'final_memory':memory_snapshot(),
     'total_seconds':time.perf_counter()-started,'filesystem_cache':'OS cache already warmed by integrity tests; process resources started fresh',
     'image_redistribution_rights_verified':False,'cloud_memory_validated':False}
Path('docs/design_evidence/phase05/performance_report.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps(out,indent=2))
