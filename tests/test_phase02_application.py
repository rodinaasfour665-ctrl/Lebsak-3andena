"""Architecture/state and real-model AppTest workflow. Browser evidence is separate."""
import sys
import json
import time
import unittest
import hashlib
import threading
import tempfile
from pathlib import Path
from datetime import date
from copy import deepcopy
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from application.state import Analysis, Workspace, AnalysisJob, HISTORY_LIMIT
from application import workflow

OUT=ROOT/'tests/phase02'
OUT.mkdir(exist_ok=True)
REFERENCE=json.loads((ROOT/'tests/phase01/reference_prediction.json').read_text())['canonical_result']
INPUTS={'product_name':'Pink Layered Ruffle Gown','product_type':'dReSs',
        'description':'Pink floor-length evening dress with layered ruffles and a voluminous silhouette.',
        'launch_date':date(2026,12,13)}
EVIDENCE={'navigation':{},'session':{},'component':{'browser_evidence':'tests/phase02/browser_test_results.json','python_only_is_not_browser_proof':True},'end_to_end':{},'architecture':{}}


def draft():
    w=Workspace()
    w.current.set_image((ROOT/'demo/test_product.jpg').read_bytes(),'test_product.jpg')
    w.current.update(**INPUTS)
    w.current.update(category_confirmed=True)
    return w


def queued():
    w=draft()
    a=w.current
    a.pending_job=AnalysisJob('unit-job',a.analysis_id,a.fingerprint(),a.image_bytes,
        a.product_name,'Dress',a.description,a.launch_date,True,False)
    a.analysis_status='VALIDATED'
    return w


class StateTests(unittest.TestCase):
    def test_session_isolation(self):
        one,two=draft(),Workspace()
        one.current.product_name='Private input'
        one.prediction_history.append({'example':True})
        self.assertEqual(two.current.product_name,'')
        self.assertIsNone(two.current.image_bytes)
        self.assertEqual(two.prediction_history,[])
        self.assertNotEqual(one.current.analysis_id,two.current.analysis_id)

    def test_image_change_resets_recognition_and_confirmation(self):
        w=draft();a=w.current
        a.recognition_result=deepcopy(REFERENCE['recognition'])
        a.recognition_fingerprint=a.image_fingerprint
        a.review_acknowledged=True
        a.validation_result={'checked':True}
        a.set_image(b'different-image','changed.png')
        self.assertIsNone(a.recognition_result)
        self.assertFalse(a.category_confirmed)
        self.assertFalse(a.review_acknowledged)
        self.assertIsNone(a.validation_result)
        self.assertEqual(a.product_name,INPUTS['product_name'])

    def test_same_image_bytes_do_not_reset(self):
        w=draft();a=w.current
        old=a.fingerprint()
        a.set_image(a.image_bytes,'renamed.jpg')
        self.assertTrue(a.category_confirmed)
        self.assertEqual(a.fingerprint(),old)

    def test_input_edit_invalidates_forecast(self):
        w=queued()
        with patch.object(workflow.services,'predict_validated_product',return_value=deepcopy(REFERENCE)):
            workflow.execute_pending(w)
        self.assertTrue(w.current.has_current_result())
        w.current.update(description='Changed product description')
        self.assertFalse(w.current.has_current_result())
        self.assertIsNone(w.current.forecast_result)
        self.assertIsNone(w.current.pending_job)
        self.assertEqual(w.current.analysis_status,'OUTDATED')
        self.assertEqual(len(w.prediction_history),1)

    def test_category_change_requires_new_confirmation(self):
        w=draft();w.current.update(product_type='T-shirt')
        self.assertFalse(w.current.category_confirmed)

    def test_fingerprint_catches_unmediated_stale_state(self):
        w=queued()
        with patch.object(workflow.services,'predict_validated_product',return_value=deepcopy(REFERENCE)):
            workflow.execute_pending(w)
        w.current.product_name='Changed outside widget adapter'
        self.assertFalse(w.current.has_current_result())

    def test_new_analysis_reset_preserves_history(self):
        w=queued()
        with patch.object(workflow.services,'predict_validated_product',return_value=deepcopy(REFERENCE)):
            workflow.execute_pending(w)
        old=w.current.analysis_id
        w.new_analysis()
        self.assertNotEqual(old,w.current.analysis_id)
        self.assertEqual(w.current.analysis_status,'EMPTY')
        self.assertIsNone(w.current.image_bytes)
        self.assertEqual(w.current.product_name,'')
        self.assertFalse(w.current.category_confirmed)
        self.assertIsNone(w.current.forecast_result)
        self.assertEqual(len(w.prediction_history),1)

    def test_no_pending_job_does_not_infer(self):
        w=draft()
        with patch.object(workflow.services,'predict_validated_product',side_effect=AssertionError('Unexpected inference')):
            self.assertEqual(workflow.execute_pending(w),'NO_PENDING_JOB')
        self.assertEqual(w.inference_calls,0)

    def test_claimed_job_rerun_does_not_infer(self):
        w=queued();a=w.current
        a.attempted_jobs.add(a.pending_job.job_id);a.analysis_status='PROCESSING'
        with patch.object(workflow.services,'predict_validated_product',side_effect=AssertionError('Unexpected retry')):
            self.assertEqual(workflow.execute_pending(w),'INTERRUPTED')

    def test_same_job_cannot_be_claimed_twice(self):
        w=queued()
        def delayed(**kwargs):
            time.sleep(.1)
            return deepcopy(REFERENCE)
        with patch.object(workflow.services,'predict_validated_product',side_effect=delayed) as predict:
            with ThreadPoolExecutor(max_workers=2) as executor:
                statuses=list(executor.map(lambda _:workflow.execute_pending(w),range(2)))
        self.assertEqual(predict.call_count,1)
        self.assertIn('SUCCESS',statuses)
        self.assertEqual(w.inference_calls,1)

    def test_failure_preserves_inputs_and_requires_explicit_retry(self):
        w=queued()
        with patch.object(workflow.services,'predict_validated_product',side_effect=RuntimeError('Injected test failure')) as predict:
            self.assertEqual(workflow.execute_pending(w),'FAILED')
            self.assertEqual(workflow.execute_pending(w),'FAILED')
            self.assertEqual(predict.call_count,1)
        self.assertEqual(w.current.image_bytes,(ROOT/'demo/test_product.jpg').read_bytes())
        self.assertEqual(w.current.product_name,INPUTS['product_name'])
        self.assertIn('Injected test failure',w.current.error_message)
        self.assertFalse(w.current.has_current_result())

    def test_backend_non_success_statuses_never_show_results(self):
        for status in ['CONFIRMATION_REQUIRED','REVIEW_REQUIRED']:
            with self.subTest(status=status):
                w=queued()
                with patch.object(workflow.services,'predict_validated_product',return_value={'status':status,'forecast':None}):
                    self.assertEqual(workflow.execute_pending(w),status)
                self.assertFalse(w.current.has_current_result())
                self.assertEqual(w.prediction_history,[])

    def test_preflight_model_failure_is_recoverable(self):
        w=draft()
        with patch.object(workflow.services,'recognize_product',side_effect=RuntimeError('Injected recognition failure')):
            self.assertEqual(workflow.prepare_job(w),'FAILED')
        self.assertIsNone(w.current.pending_job)
        self.assertIn('Injected recognition failure',w.current.error_message)
        self.assertEqual(w.current.product_name,INPUTS['product_name'])
        self.assertEqual(w.inference_calls,0)

    def test_reset_during_execution_discards_late_result(self):
        w=queued()
        def reset(**kwargs):
            w.new_analysis()
            return deepcopy(REFERENCE)
        with patch.object(workflow.services,'predict_validated_product',side_effect=reset):
            self.assertEqual(workflow.execute_pending(w),'OUTDATED')
        self.assertIsNone(w.current.forecast_result)
        self.assertEqual(w.prediction_history,[])

    def test_history_is_detached_and_deduplicated(self):
        w=queued()
        with patch.object(workflow.services,'predict_validated_product',return_value=deepcopy(REFERENCE)):
            workflow.execute_pending(w)
        w.remember();self.assertEqual(len(w.prediction_history),1)
        job=w.current.completed_job_id
        w.current.product_name='Modified'
        w.open_history(job)
        self.assertTrue(w.current.has_current_result())
        self.assertEqual(w.current.product_name,INPUTS['product_name'])
        w.current.forecast_result['forecast']['expected_demand']=-1
        self.assertEqual(w.prediction_history[0]['analysis'].forecast_result['forecast']['expected_demand'],5.685413180477759)


class AppTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from streamlit.testing.v1 import AppTest
        cls.AppTest=AppTest
        cls.storage=tempfile.TemporaryDirectory()
        cls.storage_env=patch.dict('os.environ',{'LEBSAK_WORKSPACE_DIR':cls.storage.name})
        cls.storage_env.start()
        cls.addClassCleanup(cls.storage.cleanup)
        cls.addClassCleanup(cls.storage_env.stop)

    def app(self):
        return self.AppTest.from_file(str(ROOT/'streamlit_app.py')).run(timeout=60)

    def assert_no_errors(self,app):
        self.assertEqual([error.message for error in app.exception],[])

    def test_startup_and_twelve_pages(self):
        from components.navigation import ROUTES
        app=self.app();self.assert_no_errors(app)
        self.assertEqual(len(ROUTES),12)
        for route,(_,filename) in ROUTES.items():
            app.switch_page('views/'+filename).run(timeout=30)
            self.assert_no_errors(app)
        EVIDENCE['architecture']['registered_pages']={key:title for key,(title,_) in ROUTES.items()}

    def test_home_native_navigation(self):
        app=self.app()
        app.button[0].click().run()
        self.assert_no_errors(app)
        self.assertEqual([input.label for input in app.text_input][:2],['Product name','Product category'])
        EVIDENCE['navigation']['native_home_to_studio']=True

    def test_python_component_event_handler(self):
        from components.launch import handle_launch
        w=Workspace()
        self.assertIsNone(handle_launch(w,'untrusted_route'))
        self.assertEqual(w.component_events,0)
        self.assertEqual(handle_launch(w,'start_analysis'),'studio')
        self.assertEqual(w.component_events,1)
        EVIDENCE['component']['python_trigger_handler']=True

    def test_direct_result_route_guards(self):
        app=self.app()
        with patch.object(workflow.services,'predict_validated_product',side_effect=AssertionError('Guard started inference')):
            for filename in ['results.py','inventory.py']:
                app.switch_page('views/'+filename).run()
                self.assert_no_errors(app)
                self.assertTrue(any('session may be new' in item.value for item in app.info))
        EVIDENCE['navigation']['new_session_result_guards']=True

    def test_processing_without_pending_job(self):
        app=self.app()
        with patch.object(workflow.services,'predict_validated_product',side_effect=AssertionError('Unexpected inference')):
            app.switch_page('views/processing.py').run()
        self.assert_no_errors(app)
        self.assertTrue(any('No validated analysis job' in item.value for item in app.info))

    def test_real_upload_state_to_result_workflow(self):
        app=self.app()
        app.button[0].click().run()
        w=app.session_state['tp_workspace'];a=w.current
        # AppTest has no supported file-uploader setter. Exercise its durable
        # upload-state boundary here; actual native file upload is browser-tested.
        a.set_image((ROOT/'demo/test_product.jpg').read_bytes(),'test_product.jpg')
        app.run(timeout=60)
        self.assertEqual(a.recognition_result['suggested_type'],'Dress')
        app.text_input[0].input(INPUTS['product_name']).run()
        app.text_input[1].input(INPUTS['product_type']).run()
        app.text_area[0].input(INPUTS['description']).run()
        app.date_input[0].set_value(INPUTS['launch_date']).run()
        app.button[1].click().run(timeout=60)
        self.assertEqual(a.analysis_status,'CONFIRMATION_REQUIRED')
        self.assertEqual(w.inference_calls,0)
        app.checkbox[0].check().run()
        with patch.object(workflow.services,'predict_validated_product',wraps=workflow.services.predict_validated_product) as predict:
            app.button[1].click().run(timeout=90)
            self.assert_no_errors(app)
            next(button for button in app.button if button.label=='Continue to Full Analysis').click().run(timeout=90)
            self.assert_no_errors(app)
            self.assertTrue(a.has_current_result())
            f=a.forecast_result['forecast']
            self.assertEqual(f['expected_demand'],5.685413180477759)
            self.assertEqual(f['weekly_demand'],REFERENCE['forecast']['weekly_demand'])
            self.assertEqual(f['feature_audit']['raw_feature_count'],437)
            self.assertEqual(f['feature_audit']['transformed_feature_count'],594)
            self.assertEqual(f['inventory']['safety_stock'],137)
            self.assertEqual(f['inventory']['recommended_stock'],143)
            self.assertEqual(app.metric[0].label,'Expected four-week demand')
            for page in ['explorer.py','inventory.py','results.py','processing.py','history.py','results.py']:
                app.switch_page('views/'+page).run(timeout=60)
                self.assert_no_errors(app)
            self.assertEqual(predict.call_count,1)
            self.assertEqual(w.inference_calls,1)
        self.assertEqual(len(w.prediction_history),1)
        app.switch_page('views/studio.py').run()
        self.assertEqual(app.text_input[0].value,INPUTS['product_name'])
        self.assertEqual(app.text_input[1].value,'dReSs')
        self.assertEqual(a.image_bytes,(ROOT/'demo/test_product.jpg').read_bytes())
        app.text_input[0].input('Edited Gown').run()
        self.assertEqual(a.analysis_status,'OUTDATED')
        app.switch_page('views/results.py').run()
        self.assertEqual(len(app.metric),0)
        app.switch_page('views/history.py').run()
        app.button[0].click().run()
        self.assertEqual(app.metric[0].value,'5.6854 units')
        EVIDENCE['end_to_end']['actual_reference_result']=deepcopy(w.current.forecast_result)
        EVIDENCE['end_to_end']['real_inference_calls_during_navigation']=w.inference_calls
        EVIDENCE['end_to_end']['automatic_results_route']=True
        EVIDENCE['end_to_end']['input_preservation_and_stale_result_guard']=True
        EVIDENCE['session']['real_workflow_history_entries']=len(w.prediction_history)

    def test_real_genuine_conflict_and_retry(self):
        w=draft();a=w.current
        a.update(description='A cotton T-shirt.')
        self.assertEqual(workflow.prepare_job(w),'REVIEW_REQUIRED')
        self.assertIsNone(a.pending_job)
        self.assertEqual(w.inference_calls,0)
        a.update(description=INPUTS['description'])
        self.assertEqual(workflow.prepare_job(w),'VALIDATED')
        with patch.object(workflow.services,'predict_validated_product',side_effect=RuntimeError('Injected failure')):
            self.assertEqual(workflow.execute_pending(w),'FAILED')
        old_id=a.pending_job.job_id
        self.assertEqual(workflow.prepare_job(w),'VALIDATED')
        self.assertNotEqual(old_id,a.pending_job.job_id)
        self.assertEqual(workflow.execute_pending(w),'SUCCESS')
        self.assertEqual(a.forecast_result['forecast']['expected_demand'],5.685413180477759)
        EVIDENCE['end_to_end']['genuine_conflict_then_failure_retry']=True

    def test_unknown_category_stays_in_studio(self):
        app=self.app();app.button[0].click().run()
        w=draft();w.current.update(product_type='not-a-category')
        app.session_state['tp_workspace']=w
        app.run(timeout=60)
        app.button[1].click().run()
        self.assert_no_errors(app)
        self.assertEqual(w.inference_calls,0)
        self.assertTrue(any('Unsupported' in item.value for item in app.error))

    def test_research_and_history_foundations_are_real(self):
        app=self.app();app.switch_page('views/research.py').run()
        self.assert_no_errors(app)
        self.assertGreater(len(app.dataframe),0)
        app.switch_page('views/history.py').run()
        self.assertTrue(any('not permanent cloud storage' in item.value for item in app.info))


class Result(unittest.TextTestResult):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs);self.passed=[]
    def addSuccess(self,test):
        self.passed.append(test.id());super().addSuccess(test)
    def stopTestRun(self):
        names={'architecture':'architecture_report','navigation':'navigation_test_results','session':'session_state_test_results','component':'component_integration_results','end_to_end':'end_to_end_test_results'}
        for key,filename in names.items():
            EVIDENCE[key]['successful_test_methods']=[name for name in self.passed if ('.StateTests.' in name if key=='session' else '.AppTests.' in name)]
            (OUT/(filename+'.json')).write_text(json.dumps(EVIDENCE[key],indent=2),encoding='utf-8')
        summary={'tests_run':self.testsRun,'passed':len(self.passed),'failures':len(self.failures),'errors':len(self.errors),
                 'failure_details':[(str(test),trace) for test,trace in self.failures+self.errors],
                 'successful_tests':self.passed,'scope':'State-unit tests use captured real-result fixtures and fault injection where needed; AppTest integration runs real models. Browser JS/upload testing is recorded separately.'}
        (OUT/'test_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
        super().stopTestRun()


if __name__=='__main__':
    tick=time.perf_counter()
    result=unittest.TextTestRunner(verbosity=2,resultclass=Result).run(unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__]))
    summary=json.loads((OUT/'test_summary.json').read_text());summary['suite_seconds']=time.perf_counter()-tick
    (OUT/'test_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    sys.exit(0 if result.wasSuccessful() else 1)
