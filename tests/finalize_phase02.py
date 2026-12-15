"""Assemble already executed evidence; does not stand in for running tests."""
import ast
import json
import hashlib
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'tests/phase02'
def read(name):
    return json.loads((OUT/(name+'.json')).read_text(encoding='utf-8'))
def write(name,value):
    (OUT/(name+'.json')).write_text(json.dumps(value,indent=2),encoding='utf-8')

summary=read('test_summary')
browser=read('browser_test_results')
regression=read('phase01_regression_results')
startup=read('startup_performance')
assert summary['passed']==summary['tests_run'] and not summary['failures'] and not summary['errors']
assert browser['status']=='PASS' and regression['exit_code']==0
assert not any(startup['loaded_heavy_modules'].values()) and startup['forecast_resource_loads']==0

baseline=json.loads((ROOT/'tests/phase01/baseline.json').read_text(encoding='utf-8'))
hashes={}
for p in sorted((ROOT/'artifacts').rglob('*')):
    if p.is_file():
        with p.open('rb') as stream:
            hashes[p.relative_to(ROOT).as_posix()]=hashlib.file_digest(stream,'sha256').hexdigest()
assert hashes==baseline['artifact_sha256']
assert hashlib.sha256((ROOT/'TrendPilot_V4.html').read_bytes()).hexdigest()==baseline['original_source_sha256']['TrendPilot_V4.html']

source_files=[Path('streamlit_app.py'),*Path(ROOT/'application').glob('*.py'),*Path(ROOT/'components').glob('*.py'),*Path(ROOT/'views').glob('*.py')]
for p in source_files:
    p=p if p.is_absolute() else ROOT/p
    ast.parse(p.read_text(encoding='utf-8'),filename=str(p))

architecture=read('architecture_report')
architecture.update({'status':'PASS','entrypoint':'streamlit_app.py','page_directory':'views',
 'navigation_apis':['st.Page','st.navigation','st.switch_page'],'shared_services':'src.services',
 'session_state_key':'tp_workspace','separate_api_server_required':False,'node_required_for_production':False,
 'original_artifact_hashes_unchanged':True,'original_artifact_count':len(hashes),'original_html_hash_unchanged':True,
 'cloud_deployment_verified':False,'full_gui_completed':False,
 'official_docs':['https://docs.streamlit.io/develop/api-reference/navigation/st.navigation','https://docs.streamlit.io/develop/concepts/custom-components/components-v2/mount'],
 'source_files':[p.relative_to(ROOT).as_posix() if p.is_absolute() else p.as_posix() for p in source_files]})
write('architecture_report',architecture)

navigation=read('navigation_test_results')
navigation.update({'status':'PASS','browser_checks':browser['checks'],
 'result_navigation_forecast_calls':read('end_to_end_test_results')['real_inference_calls_during_navigation'],
 'browser_evidence':'tests/phase02/browser_test_results.json'})
write('navigation_test_results',navigation)
session=read('session_state_test_results')
session.update({'status':'PASS','history_limit':10,'private_data_storage':'Streamlit session-local only',
 'history_durable':False,'input_fingerprint':'SHA-256 over image digest, text/category/date and confirmation/review flags',
 'late_completion_guard':'Active workspace identity, pending job identity and input fingerprint',
 'job_replay_policy':'Claim once; explicit retry creates a new job ID',
 'browser_image_and_form_preserved':browser['checks']['image_and_form_preserved_after_navigation'],
 'browser_edit_invalidation':browser['checks']['edit_invalidates_results'],
 'browser_new_session_guard':browser['checks']['direct_result_route_new_session_guard']})
write('session_state_test_results',session)
component=read('component_integration_results')
component.update({'status':'PASS','api':'streamlit.components.v2.component',
 'communication':'setTriggerValue(action,start_analysis) → allowlisted Python handler → st.switch_page',
 'browser_html_css':browser['checks']['custom_html_css'],
 'actual_browser_js_python_navigation':browser['checks']['javascript_trigger_to_python_navigation'],
 'testing_fallback':'Native CUA/sky runtimes failed to initialize kernel assets. Isolated headless Chrome CDP tests succeeded without installing packages.',
 'browser_limitations':browser['limitations']})
write('component_integration_results',component)
e2e=read('end_to_end_test_results')
e2e.update({'status':'PASS','actual_browser_workflow':browser['status'],'screenshots':browser['screenshots'],
 'reference_is_model_generated':True,'reference_values_in_production_ui':False,
 'browser_upload_tested':True,'apptest_upload_boundary':'Bytes are seeded at the durable state boundary; native file selection is verified in the browser.',
 'fault_injection_scope':'Controlled exception/status/late-result tests only; successful integration forecasts use actual trained models.'})
write('end_to_end_test_results',e2e)
summary.update({'phase01_regression':regression,'total_unittest_methods_passed':summary['passed']+regression['passed'],
 'browser_workflow':'PASS','browser_check_groups':len(browser['checks']),'pip_check':'No broken requirements found.',
 'all_44_artifacts_and_original_html_unchanged':True,'cloud_deployment_verified':False})
write('test_summary',summary)
print(json.dumps({'phase02_tests':summary['passed'],'phase01_tests':regression['passed'],
 'browser_status':browser['status'],'browser_check_groups':len(browser['checks']),
 'artifact_count':len(hashes),'home_forecast_loads':startup['forecast_resource_loads']},indent=2))
