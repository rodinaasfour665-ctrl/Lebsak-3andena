"""Scientific integration tests; real model fixtures, synthetic arithmetic checks."""
import sys,json,unittest,hashlib,time
from pathlib import Path
from copy import deepcopy
from unittest.mock import patch
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.experimental_distribution import load_candidate,reconstruct,quantile,demand_distribution,verify_manifest,validate_config,PACKAGE
from src.inventory_simulation import simulate,decide
OUT=ROOT/'tests/phase02_5'
BUSINESS=dict(cost=350,price=650,salvage=100,budget=17500,existing_inventory=0)


class ScientificTests(unittest.TestCase):
    def test_invalid_residual_arrays(self):
        from src.experimental_distribution import validate_residuals
        for array in [np.array([]),np.array([2.,1.]),np.array([np.nan]),np.array([[1.]]),np.array(['bad'],dtype=object)]:
            with self.subTest(array=str(array)),self.assertRaises(ValueError):validate_residuals(array,'test')
    def test_manifest_and_compatibility(self):
        self.assertEqual(verify_manifest(),78)
        c=load_candidate()
        self.assertEqual(sum(c.config['group_counts'].values()),5525)
        self.assertTrue(all(not a.flags.writeable for a in c.arrays.values()))
        from src.resources import get_forecast_resources
        bad=deepcopy(c.config);bad['booster_text_sha256']='bad'
        with self.assertRaises(ValueError):validate_config(bad,get_forecast_resources().regression_model)
        bad=deepcopy(c.config);bad['model_features']=593
        with self.assertRaises(ValueError):validate_config(bad,get_forecast_resources().regression_model)

    def test_groups_boundaries_and_fallback(self):
        c=load_candidate()
        for prediction,expected in [(0,'0-10'),(10,'0-10'),(10.0001,'10-30'),(30,'10-30'),(30.0001,'30-100'),(100,'30-100'),(100.0001,'100+')]:
            with self.subTest(prediction=prediction):
                _,info=reconstruct(prediction,c.config,c.arrays);self.assertEqual(info['group'],expected)
        arrays=dict(c.arrays);del arrays['group_0_residuals']
        _,info=reconstruct(5,c.config,arrays);self.assertTrue(info['fallback_used'])
        arrays['group_0_residuals']=np.zeros(99)
        self.assertTrue(reconstruct(5,c.config,arrays)[1]['fallback_used'])

    def test_rounding_quantiles_and_zero(self):
        c=load_candidate();config=deepcopy(c.config);config['minimum_group_size']=1
        arrays={'group_0_residuals':np.array([-.1,0,.05,.15]),config['global_fallback_key']:np.zeros(2)}
        samples,_=reconstruct(0,config,arrays)
        np.testing.assert_array_equal(samples,[0,0,1,2])
        self.assertEqual(quantile(samples,.75),1)
        for value in [float('nan'),float('inf'),-1]:
            with self.assertRaises(ValueError):reconstruct(value,c.config,c.arrays)

    def test_explicit_opt_in(self):
        for value in [False,None,1,'true']:
            with self.subTest(value=value),self.assertRaises(ValueError):demand_distribution(5,experimental_opt_in=value)

    def test_real_original_and_experimental_fixture(self):
        from src.services import predict_validated_product
        result=predict_validated_product((ROOT/'demo/test_product.jpg').read_bytes(),'Pink Layered Ruffle Gown','Dress',
            'Pink floor-length evening dress with layered ruffles and a voluminous silhouette.','2026-12-13',category_confirmed=True)
        baseline=json.loads((ROOT/'tests/phase01/reference_prediction.json').read_text())['canonical_result']['forecast']
        f=result['forecast']
        for key in ['expected_demand','weekly_demand','inventory','prediction_interval','feature_audit','similar_products']:
            self.assertEqual(f[key],baseline[key])
        self.assertEqual(f['model_provenance']['weekly_config_method'],'Reconciled LightGBM')
        self.assertAlmostEqual(sum(f['weekly_demand']),f['expected_demand'])
        fixture=json.loads((PACKAGE/'candidate_artifacts/reference_product_expected_output.json').read_text())
        simulation=simulate(f['expected_demand'],experimental_opt_in=True,**BUSINESS)
        self.assertEqual(simulation['prediction_interval'],fixture['prediction_interval'])
        self.assertEqual(simulation['order_quantity'],fixture['recommended_order_quantity'])
        self.assertAlmostEqual(simulation['critical_ratio'],fixture['critical_ratio'])
        self.assertAlmostEqual(simulation['estimated_stockout_risk']*100,fixture['estimated_stockout_risk_pct'])
        self.assertAlmostEqual(simulation['estimated_overstock_risk']*100,fixture['estimated_overstock_risk_pct'])
        self.assertEqual(float(simulation['required_investment']),fixture['investment'])
        (OUT/'reference_prediction.json').write_text(json.dumps({'original':result,'experimental':simulation},indent=2))

    def test_legacy_weekly_label(self):
        from src.weekly_metadata import weekly_method_id
        self.assertEqual(weekly_method_id('Reconciled Random Forest'),weekly_method_id('Reconciled LightGBM'))
        with self.assertRaises(ValueError):weekly_method_id('RandomForestUnrelated')

    def test_economic_bruteforce(self):
        samples=np.array([0,0,1,2,3,5,10,12])
        for stock in [0,3,20]:
            for budget in [0,4,100,None]:
                kw=dict(cost=2,price=5,salvage=.5,budget=budget,existing_inventory=stock)
                result=decide(samples,**kw)
                orders=range(0,16 if budget is None else min(16,budget//2+1))
                losses=[decide(samples,strategy='what_if',order_quantity=q,**kw)['simulated_economic_loss'] for q in orders]
                self.assertAlmostEqual(result['simulated_economic_loss'],min(losses))

    def test_decimal_budgets(self):
        for budget,affordable in [('0.3',3),('0.299999',2),('0',0)]:
            result=decide(np.array([10,20]),cost='0.1',price='0.2',salvage=0,budget=budget)
            self.assertEqual(result['order_quantity'],affordable)
        self.assertEqual(decide(np.array([2,3]),cost=1,price=2,salvage=0,budget=None,existing_inventory=100)['order_quantity'],0)

    def test_availability_feasibility_and_metrics(self):
        samples=np.array([0,2,4,10])
        kw=dict(cost=2,price=4,salvage=0,existing_inventory=0,strategy='availability',service_level=.9)
        low=decide(samples,budget=4,**kw)
        high=decide(samples,budget=20,**kw)
        self.assertFalse(low['service_level_feasible']);self.assertTrue(high['service_level_feasible'])
        self.assertEqual(low['additional_budget_required'],'16')
        self.assertNotEqual(low['estimated_cycle_service_level'],low['estimated_fill_rate'])

    def test_equal_demand_stock_and_budget_violations(self):
        r=decide(np.array([3,3,3]),strategy='what_if',order_quantity=3,cost=1,price=2,salvage=0,budget=2)
        self.assertFalse(r['within_budget']);self.assertEqual(r['estimated_stockout_risk'],0)
        self.assertEqual(r['estimated_overstock_risk'],0);self.assertEqual(r['estimated_cycle_service_level'],1)
        self.assertEqual(r['estimated_fill_rate'],1)

    def test_reject_invalid_business_inputs(self):
        invalid=[dict(cost=0),dict(cost=-1),dict(price=350),dict(salvage=350),dict(salvage=-1),dict(budget=-1),dict(existing_inventory=1.2),dict(order_quantity=-1,strategy='what_if'),dict(cost=float('inf')),dict(price=float('nan')),dict(strategy='availability',service_level=1)]
        for change in invalid:
            with self.subTest(change=change),self.assertRaises(ValueError):decide(np.array([1,2]),**{**BUSINESS,**change})

    def test_ui_opt_in_reuses_forecast(self):
        from streamlit.testing.v1 import AppTest
        from application.state import Workspace
        evidence=json.loads((OUT/'reference_prediction.json').read_text())
        w=Workspace();a=w.current
        a.set_image((ROOT/'demo/test_product.jpg').read_bytes(),'test_product.jpg')
        a.product_name='Pink Layered Ruffle Gown';a.product_type='Dress';a.description='Pink dress';a.category_confirmed=True
        a.forecast_result=evidence['original'];a.completed_fingerprint=a.fingerprint();a.completed_analysis_id=a.analysis_id;a.analysis_status='SUCCESS'
        app=AppTest.from_file(str(ROOT/'streamlit_app.py')).run()
        app.session_state['tp_workspace']=w
        app.switch_page('views/inventory.py').run()
        self.assertFalse(app.checkbox[0].value)
        self.assertEqual(len(app.number_input),0)
        self.assertTrue(any('retrospective evaluation' in x.value for x in app.warning))
        with patch('src.services.predict_validated_product',side_effect=AssertionError('Repeated inference')),patch('src.encoder_adapter.encode_image',side_effect=AssertionError('Repeated image encoding')):
            app.checkbox[0].check().run()
            values={'Available budget (EGP, one product)':17500.,'Unit cost (EGP)':350.,'Selling price (EGP)':650.,'Salvage value (EGP)':100.}
            for widget in app.number_input:
                if widget.label in values:widget.set_value(values[widget.label])
            app.run()
            next(button for button in app.button if button.label=='Run experimental simulation').click().run()
            self.assertEqual(len(app.exception),0)
            self.assertTrue(any('"order_quantity": 3' in x.value for x in app.json))
            app.radio[0].set_value('Availability Priority').run()
            next(button for button in app.button if button.label=='Run experimental simulation').click().run()
            self.assertEqual(len(app.exception),0)
            self.assertTrue(any('requested_service_level' in x.value for x in app.json))
            app.radio[0].set_value('What-if Simulation').run()
            next(widget for widget in app.number_input if widget.label=='Custom order quantity (units)').set_value(100).run()
            next(button for button in app.button if button.label=='Run experimental simulation').click().run()
            self.assertEqual(len(app.exception),0)
            self.assertTrue(any('exceeds the available budget' in x.value for x in app.error))
            self.assertGreater(len(app.dataframe),0)
            app.switch_page('views/results.py').run()
            self.assertTrue(app.checkbox[0].value)
            app.switch_page('views/inventory.py').run()
            self.assertEqual(next(x for x in app.number_input if x.label=='Unit cost (EGP)').value,350.)
        (OUT/'ui_integration.json').write_text(json.dumps({'AppTest_launched':True,'opt_in_default':False,'warning_visible':True,'forecast_reused':True,'all_three_strategy_controls_executed':True,'budget_violation_visible':True,'page_navigation_preserved_inputs':True,'browser_js_tested_this_phase':False},indent=2))

    def test_original_artifacts_preserved(self):
        before=json.loads((OUT/'original_artifact_hashes.json').read_text())
        for name,digest in before.items():self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest)


if __name__=='__main__':
    started=time.perf_counter()
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__]))
    (OUT/'scientific_test_summary.json').write_text(json.dumps({'tests_run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'seconds':time.perf_counter()-started,'details':[(str(t),e) for t,e in result.failures+result.errors]},indent=2))
    sys.exit(0 if result.wasSuccessful() else 1)
