"""Fresh real inference evidence, never application constants."""
from pathlib import Path
from datetime import date
import sys,json,time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.services import predict_validated_product
from src.inventory_simulation import simulate
from src.experimental_distribution import demand_distribution
start=time.perf_counter()
result=predict_validated_product(Path('demo/test_product.jpg').read_bytes(),
    'Pink Layered Ruffle Gown','Dress',
    'Pink floor-length evening dress with layered ruffles and a voluminous silhouette.',
    date(2026,12,13),category_confirmed=True)
f=result['forecast']
assert f['expected_demand']==5.685413180477759
baseline=json.loads(Path('docs/design_evidence/phase04/reference_prediction.json').read_text(encoding='utf-8'))['forecast']
assert f['weekly_demand']==baseline['weekly_demand']
expected=[2.002981461101966,1.0252063178716009,1.4043654770397231,1.2528599244644683]
maximum_decimal_difference=max(abs(actual-reference) for actual,reference in zip(f['weekly_demand'],expected))
assert maximum_decimal_difference<1e-12
assert f['feature_audit']['raw_feature_count']==437 and f['feature_audit']['transformed_feature_count']==594
_,distribution=demand_distribution(f['expected_demand'],experimental_opt_in=True)
scenario=simulate(f['expected_demand'],experimental_opt_in=True,strategy='economic',
    cost=350,price=650,salvage=100,budget=17500,existing_inventory=0)
assert distribution['prediction_interval']==[0,19] and scenario['order_quantity']==3
Path('docs/design_evidence/phase05/reference_prediction.json').write_text(json.dumps(
    {'status':'PASS','actual_result':result,'experimental_distribution':distribution,'actual_inventory_scenario':scenario,
     'exact_weekly_match_to_preintegration_baseline':True,'maximum_difference_from_supplied_weekly_decimals':maximum_decimal_difference,
     'inference_and_experimental_seconds':time.perf_counter()-start},indent=2),encoding='utf-8')
print('Actual forecast, weekly values, feature counts, interval and original business scenario matched.')
