"""Fresh process metadata/descriptors benchmark; never loads AI encoders."""
import sys,time,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
started=time.perf_counter()
from runtime_metrics import memory_snapshot
from src import catalog
from src.visual_descriptors import describe
imports=time.perf_counter()-started
start=time.perf_counter();first=catalog.browse();cold=time.perf_counter()-start
start=time.perf_counter();catalog.browse('dress',sort='Name',page=3);warm=time.perf_counter()-start
start=time.perf_counter();visual=describe(Path('demo/test_product.jpg').read_bytes());elapsed=time.perf_counter()-start
result={'import_seconds':imports,'catalog_first_page_seconds':cold,'catalog_filter_seconds':warm,
 'descriptor_seconds':elapsed,'memory':memory_snapshot(),
 'torch_loaded':'torch' in sys.modules,'transformers_loaded':'transformers' in sys.modules,
 'catalog_rows':first['total'],'categories':len(catalog.options()['product_type_name']),
 'colors':len(catalog.options()['colour_group_name']),'available_fields':catalog.FIELDS,
 'article_photographs_in_package':0,'image_modality_flag_is_not_photo_availability':True,
 'photo_redistribution_rights_verified':False,'scientific_production_approved':False}
Path('docs/design_evidence/phase04/catalog_performance_audit.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
