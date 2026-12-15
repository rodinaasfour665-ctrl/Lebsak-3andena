"""Real-model scientific parity plus UI/storage contracts for phases 06–09."""
import unittest,json,tempfile,sys
from pathlib import Path
from datetime import date
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from application.state import Analysis,Workspace
from src import services
IMAGE=(ROOT/'demo/test_product.jpg').read_bytes()
INPUT=dict(product_name='Pink Layered Ruffle Gown',product_type='Dress',description='Pink floor-length evening dress with layered ruffles and a voluminous silhouette.',launch_date=date(2026,12,13),category_confirmed=True)

def completed():
    a=Analysis();a.set_image(IMAGE,'test_product.jpg');a.update(**INPUT)
    a.forecast_result=json.loads((ROOT/'docs/design_evidence/phase04/reference_prediction.json').read_text())
    a.completed_analysis_id=a.analysis_id;a.completed_fingerprint=a.fingerprint();a.completed_job_id='fixture-job';a.analysis_status='SUCCESS'
    return a

class Phase06Tests(unittest.TestCase):
    def test_failed_stage_and_claimed_job_are_not_replayed(self):
        from application.workflow import prepare_job,execute_pending
        a=Analysis();a.set_image(IMAGE);a.update(**INPUT);w=Workspace(current=a)
        self.assertEqual(prepare_job(w),'VALIDATED');events=[]
        with patch('src.encoder_adapter.encode_text',side_effect=RuntimeError('Injected text failure')):
            self.assertEqual(execute_pending(w,progress=events.append),'FAILED')
        self.assertEqual(events[-1]['stage'],'text');self.assertEqual(events[-1]['status'],'failed')
        self.assertEqual(execute_pending(w,progress=events.append),'FAILED')
        self.assertEqual(w.inference_calls,1);self.assertIsNone(a.forecast_result)
    def test_actual_progress_and_reference_parity(self):
        from src.progress import STAGES
        events=[];result=services.predict_validated_product(IMAGE,**INPUT,progress_callback=events.append)
        self.assertEqual(result['forecast']['expected_demand'],5.685413180477759)
        self.assertEqual(result['forecast']['weekly_demand'],completed().forecast_result['forecast']['weekly_demand'])
        self.assertEqual([e['stage'] for e in events if e['status']=='complete'],[key for key,_ in STAGES])
        self.assertEqual(result['forecast']['feature_audit']['transformed_feature_count'],594)
        out=ROOT/'docs/design_evidence/phase06'
        (out/'actual_processing_events.json').write_text(json.dumps(events,indent=2))
        (out/'reference_prediction.json').write_text(json.dumps(result,indent=2))
    def test_conflict_blocks_further_stages(self):
        events=[];inputs=dict(INPUT,product_type='T-shirt')
        result=services.predict_validated_product(IMAGE,**inputs,progress_callback=events.append)
        self.assertEqual(result['status'],'REVIEW_REQUIRED')
        self.assertEqual(events[-1]['status'],'blocked')
        self.assertFalse(any(e['stage']=='forecast' for e in events))
    def test_chart_values_and_no_inference_navigation(self):
        from components.editorial import weekly_chart
        a=completed();f=a.forecast_result['forecast']
        self.assertEqual(list(weekly_chart(f).data[0].y),f['weekly_demand'])
        self.assertAlmostEqual(weekly_chart(f,'Cumulative').data[0].y[-1],f['expected_demand'])
        from streamlit.testing.v1 import AppTest
        app=AppTest.from_file(str(ROOT/'streamlit_app.py')).run(timeout=30)
        app.session_state['tp_workspace']=Workspace(current=a)
        with patch.object(services,'predict_validated_product',side_effect=AssertionError('Unexpected inference')):
            app.switch_page('views/results.py').run(timeout=30)
            self.assertEqual(list(app.exception),[])
            app.radio[0].set_value('Cumulative').run(timeout=30)
            self.assertEqual(list(app.exception),[])
            self.assertEqual(app.metric[0].value,'5.6854 units')
    def test_discover_available_without_models(self):
        from streamlit.testing.v1 import AppTest
        app=AppTest.from_file(str(ROOT/'streamlit_app.py')).run(timeout=30)
        with patch.object(services,'predict_validated_product',side_effect=AssertionError('Unexpected inference')):
            app.switch_page('views/discover.py').run()
        self.assertEqual(list(app.exception),[])
        self.assertTrue(any(x.label=='View product' for x in app.button))

class Phase07Tests(unittest.TestCase):
    def test_real_strategies_and_reference_distribution(self):
        from src.inventory_simulation import simulate
        from src.experimental_distribution import demand_distribution
        point=completed().forecast_result['forecast']['expected_demand']
        _,info=demand_distribution(point,experimental_opt_in=True)
        self.assertEqual(info['prediction_interval'],[0,19])
        common=dict(cost=350,price=650,salvage=100,budget=17500,existing_inventory=0,experimental_opt_in=True)
        self.assertEqual(simulate(point,strategy='economic',**common)['order_quantity'],3)
        availability=simulate(point,strategy='availability',service_level=.99,**dict(common,budget=0))
        self.assertFalse(availability['service_level_feasible'])
        self.assertFalse(simulate(point,strategy='what_if',order_quantity=100,**common)['within_budget'])
    def test_live_business_changes_do_not_run_forecast(self):
        from streamlit.testing.v1 import AppTest
        app=AppTest.from_file(str(ROOT/'streamlit_app.py')).run(timeout=30)
        a=completed();app.session_state['tp_workspace']=Workspace(current=a)
        app.switch_page('views/inventory.py').run();self.assertEqual(len(app.number_input),0)
        with patch.object(services,'predict_validated_product',side_effect=AssertionError('Forecast repeated')),patch('src.encoder_adapter.encode_image',side_effect=AssertionError('Image encoding repeated')):
            app.checkbox[0].check().run()
            values={'Available budget (EGP, one product)':17500.,'Unit cost (EGP)':350.,'Selling price (EGP)':650.,'Salvage value (EGP)':100.}
            for widget in app.number_input:
                if widget.label in values:widget.set_value(values[widget.label])
            app.run();self.assertEqual(list(app.exception),[])
            result=app.session_state['business_'+a.analysis_id+'_result']
            self.assertEqual(result['order_quantity'],3)
            app.radio[0].set_value('Availability Priority').run();self.assertEqual(list(app.exception),[])
            app.radio[0].set_value('What-if Simulation').run();self.assertEqual(list(app.exception),[])
            self.assertTrue(a.has_current_result())

class Phase08Tests(unittest.TestCase):
    def test_research_values_have_recorded_sources(self):
        from src.research_evidence import facts
        f=facts();self.assertEqual(f['classifier']['all_test_products']['samples'],6944)
        self.assertEqual(sum(f['release']['diagnostic_checks'].values()),2)
        self.assertFalse(f['release']['production_approval'])
    def test_deterministic_insights_and_no_forecast(self):
        from src.insight_summaries import summarize
        a=completed();sentences=summarize(a.forecast_result['forecast'])
        self.assertTrue(any('Week 1' in sentence for sentence in sentences))
        from streamlit.testing.v1 import AppTest
        with tempfile.TemporaryDirectory() as root,patch.dict('os.environ',{'LEBSAK_WORKSPACE_DIR':root}):
            app=AppTest.from_file(str(ROOT/'streamlit_app.py')).run(timeout=30)
            app.session_state['tp_workspace']=Workspace(current=a)
            with patch.object(services,'predict_validated_product',side_effect=AssertionError('Unexpected inference')):
                for page in ['insights.py','research.py']:
                    app.switch_page('views/'+page).run(timeout=30)
                    self.assertEqual(list(app.exception),[])
            app.switch_page('views/insights.py').run(timeout=30)
            self.assertTrue(any('No inventory scenario' in item.value for item in app.info))

class Phase09Tests(unittest.TestCase):
    def test_future_thumbnail_manifest_preserves_identity_and_paths(self):
        from src.historical_images import resolve_thumbnail
        from PIL import Image
        with tempfile.TemporaryDirectory() as root:
            path=Path(root);Image.new('RGB',(8,8),'white').save(path/'article.png')
            (path/'manifest.json').write_text(json.dumps({'0001':'article.png','2':'../article.png','3':'missing.png'}))
            self.assertEqual(resolve_thumbnail('0001',path),path/'article.png')
            self.assertIsNone(resolve_thumbnail(1,path))
            self.assertIsNone(resolve_thumbnail('2',path));self.assertIsNone(resolve_thumbnail('3',path))
    def test_additive_legacy_schema_migration(self):
        import sqlite3
        from src.workspace_store import WorkspaceStore
        with tempfile.TemporaryDirectory() as root:
            db=sqlite3.connect(Path(root)/'workspace.sqlite3')
            db.execute('CREATE TABLE products(id TEXT PRIMARY KEY,metadata TEXT NOT NULL,image_hash TEXT NOT NULL,updated TEXT NOT NULL)')
            db.execute('INSERT INTO products VALUES(?,?,?,?)',('legacy','{"product_name":"Preserved"}','a'*64,'2026-01-01'))
            db.commit();db.close()
            record=WorkspaceStore(root).products()[0]
            self.assertEqual(record['id'],'legacy');self.assertIsNone(record['created'])
            self.assertEqual(record['metadata']['product_name'],'Preserved')
    def test_confirmed_removal_preserves_analysis_image_and_scenarios(self):
        from application.persistence import save_product,save_analysis,reopen_analysis
        from src.workspace_store import WorkspaceStore
        with tempfile.TemporaryDirectory() as root,patch.dict('os.environ',{'LEBSAK_WORKSPACE_DIR':root}):
            a=completed();save_product(a);save_analysis(a);store=WorkspaceStore(root)
            store.save_scenario(a.completed_job_id,{'result':{'order_quantity':3}})
            with self.assertRaises(ValueError):store.delete_product(a.product_id)
            store.delete_product(a.product_id,confirmed=True)
            self.assertEqual(store.products(),[]);self.assertEqual(len(store.analyses()),1)
            self.assertEqual(len(store.scenarios(a.completed_job_id)),1)
            self.assertTrue(reopen_analysis(store.analyses()[0]).has_current_result())
            with self.assertRaises(ValueError):store.save_product(IMAGE,{},a.product_id)
    def test_old_analysis_save_does_not_rollback_product_edits(self):
        from copy import deepcopy
        from application.persistence import save_product,save_analysis
        from components.editorial import save_current
        from src.workspace_store import WorkspaceStore
        with tempfile.TemporaryDirectory() as root,patch.dict('os.environ',{'LEBSAK_WORKSPACE_DIR':root}):
            a=completed();save_product(a);save_analysis(a);old=deepcopy(a)
            a.update(product_name='Edited current product');save_product(a)
            save_current(old)
            store=WorkspaceStore(root)
            self.assertEqual(store.products()[0]['metadata']['product_name'],'Edited current product')
            self.assertEqual(store.analyses()[0]['snapshot']['product_name'],INPUT['product_name'])
            self.assertIn('model_versions',store.analyses()[0]['snapshot'])
    def test_collection_status_search_and_multiple_analyses(self):
        from application.persistence import save_product,save_analysis
        from application.library import filter_products
        from src.workspace_store import WorkspaceStore
        with tempfile.TemporaryDirectory() as root,patch.dict('os.environ',{'LEBSAK_WORKSPACE_DIR':root}):
            a=completed();save_product(a);save_analysis(a);store=WorkspaceStore(root)
            self.assertEqual(filter_products(store.products(),store.analyses(),search='pink')[0]['status'],'Forecast available')
            a.completed_job_id='another-execution';save_analysis(a)
            self.assertEqual(len(WorkspaceStore(root).analyses()),2)
            a.update(description='Edited description');save_product(a)
            self.assertEqual(filter_products(store.products(),store.analyses())[0]['status'],'Reanalysis needed')
            self.assertEqual(filter_products(store.products(),store.analyses(),search='absent'),[])
    def test_archive_reopening_all_routes_without_encoding(self):
        from streamlit.testing.v1 import AppTest
        from application.persistence import save_product,save_analysis
        with tempfile.TemporaryDirectory() as root,patch.dict('os.environ',{'LEBSAK_WORKSPACE_DIR':root}):
            a=completed();save_product(a);save_analysis(a)
            app=AppTest.from_file(str(ROOT/'streamlit_app.py')).run(timeout=30)
            with patch.object(services,'predict_validated_product',side_effect=AssertionError('Unexpected forecast')),patch('src.encoder_adapter.encode_image',side_effect=AssertionError('Unexpected image encoding')):
                for destination in ['Forecast Results','Visual Feature Intelligence','Similar Products evidence','Inventory Studio','Product Insights']:
                    app.switch_page('views/history.py').run(timeout=30)
                    next(x for x in app.selectbox if x.label=='Open saved analysis in').select(destination).run()
                    next(x for x in app.button if x.label=='Open analysis').click().run(timeout=30)
                    self.assertEqual(list(app.exception),[],destination)
                    self.assertTrue(app.session_state['tp_workspace'].current.has_current_result())

if __name__=='__main__':unittest.main()
