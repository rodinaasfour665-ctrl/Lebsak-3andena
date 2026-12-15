"""Fresh-process Home measurement; does not invoke inference."""
import sys
import time
import json
from pathlib import Path
from runtime_metrics import memory_snapshot

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
started=time.perf_counter()
from streamlit.testing.v1 import AppTest
imports=time.perf_counter()-started
tick=time.perf_counter()
app=AppTest.from_file(str(ROOT/'streamlit_app.py')).run(timeout=30)
render=time.perf_counter()-tick
from src.resources import get_forecast_resources
report={'streamlit_testing_import_seconds':imports,'home_render_seconds':render,
        'total_seconds':time.perf_counter()-started,'memory':memory_snapshot(),
        'home_exceptions':[error.message for error in app.exception],
        'loaded_heavy_modules':{name:name in sys.modules for name in ['torch','sentence_transformers','lightgbm']},
        'forecast_resource_loads':get_forecast_resources.cache_info().misses,
        'scope':'Fresh Python process, Streamlit AppTest Home. Not server cold-start, browser rendering, inference or cloud memory.'}
target=ROOT/'tests/phase02/startup_performance.json'
target.parent.mkdir(exist_ok=True)
target.write_text(json.dumps(report,indent=2),encoding='utf-8')
assert not report['home_exceptions'] and not any(report['loaded_heavy_modules'].values()) and report['forecast_resource_loads']==0
print(json.dumps(report,indent=2))
