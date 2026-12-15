"""Home is asset-driven and model-free; scientific regressions live unchanged."""
import sys,json,time,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from unittest.mock import patch

class HomeTests(unittest.TestCase):
    def test_allowlisted_routes_and_what_if(self):
        from components.fashion_home import handle_action
        self.assertIsNone(handle_action('javascript:alert(1)'))
        self.assertEqual(handle_action('studio'),'studio')
        from application.state import Workspace
        w=Workspace()
        with patch('components.common.workspace',return_value=w):
            self.assertEqual(handle_action('what_if'),'inventory')

    def test_separate_assets_are_local_and_transparent(self):
        from PIL import Image
        for name in ['hoodie','sweater','trousers','jacket','bag','ribbon','podium']:
            with self.subTest(name=name):
                im=Image.open(ROOT/'frontend/assets/phase03'/f'{name}.webp')
                self.assertIn('A',im.getbands())
                low,high=im.getchannel('A').getextrema()
                self.assertEqual(low,0);self.assertGreaterEqual(high,250)

    def test_home_and_shared_navigation_do_not_load_models(self):
        from streamlit.testing.v1 import AppTest
        from src.resources import get_forecast_resources
        before=get_forecast_resources.cache_info().misses
        modules_before={name:name in sys.modules for name in ['torch','sentence_transformers','lightgbm']}
        start=time.perf_counter()
        with patch('src.services.predict_validated_product',side_effect=AssertionError('Home inference')):
            a=AppTest.from_file(str(ROOT/'streamlit_app.py')).run(timeout=60)
            self.assertEqual(len(a.exception),0)
            self.assertEqual(get_forecast_resources.cache_info().misses,before)
            self.assertEqual({name:name in sys.modules for name in modules_before},modules_before)
            a.button[0].click().run()
            self.assertEqual([x.label for x in a.text_input][:2],['Product name','Product category'])
            self.assertEqual(get_forecast_resources.cache_info().misses,before)
        from runtime_metrics import memory_snapshot
        report={'home_to_studio_seconds':time.perf_counter()-start,'process_memory':memory_snapshot(),
            'model_resource_loads':get_forecast_resources.cache_info().misses-before,
            'heavy_modules_loaded':{name:name in sys.modules for name in ['torch','sentence_transformers','lightgbm']},
            'modules_before_home':modules_before,
            'scope':'AppTest Home to empty Studio, no new model imports or resource loads. Run this file alone for a fresh-process measurement. Not Linux/cloud capacity.'}
        (ROOT/'docs/design_evidence/phase03/startup_performance.json').write_text(json.dumps(report,indent=2))

if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__]))
    (ROOT/'docs/design_evidence/phase03/home_test_results.json').write_text(json.dumps({'tests_run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'details':[(str(t),e) for t,e in result.failures+result.errors]},indent=2))
    sys.exit(0 if result.wasSuccessful() else 1)
