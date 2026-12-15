"""Finalize actual Phase 03 evidence and persistent handoff; no invented tests."""
import ast,hashlib,json,re,shutil
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/design_evidence/phase03';MEM=ROOT/'.project_memory'
def read(path):return json.loads(path.read_text(encoding='utf-8'))
browser=read(OUT/'browser_results.json');assert browser['status']=='PASS'
assert [x['width'] for x in browser['viewports']]==[1440,1280,1024,768,390]
tests=read(OUT/'home_test_results.json');assert tests['tests_run']==3 and tests['failures']==tests['errors']==0
log=(OUT/'regression_tests.log').read_text(encoding='utf-8-sig')
assert 'Ran 74 tests' in log and '\nOK' in log
startup=read(OUT/'startup_performance.json')
assert startup['model_resource_loads']==0 and not any(startup['heavy_modules_loaded'].values())
baseline=read(ROOT/'tests/phase02_5/original_artifact_hashes.json')
for name,h in baseline.items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h,name
phase01=read(ROOT/'tests/phase01/baseline.json')
assert hashlib.sha256((ROOT/'TrendPilot_V4.html').read_bytes()).hexdigest()==phase01['original_source_sha256']['TrendPilot_V4.html']
before=read(ROOT/'backups/phase03_before_visual/.project_memory/CHECKPOINT.json')
for name,h in before['source_sha256'].items():
    if name.startswith('src/'):
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h,name
for folder in ['components','views','application']:
    for path in (ROOT/folder).glob('*.py'):ast.parse(path.read_text(encoding='utf-8'))
assets=read(OUT/'assets.json')
assert len(assets)==8
for name in ['frontend/home.html','frontend/navigation.html']:
    text=(ROOT/name).read_text(encoding='utf-8');assert '\u00e2\u2020' not in text
timing=re.search(r'Ran 74 tests in ([0-9.]+)s',log)
report={'status':'COMPLETE_WITH_DOCUMENTED_ASSET_LIMITATIONS','phase':'03','public_brand':'Lebsak 3andena',
 'checkpoints':{stage:'COMPLETE' for stage in 'ABCDEFGH'},'regression_tests':74,'regression_failures':0,
 'regression_seconds':float(timing.group(1)),'standalone_home_tests':3,'browser_status':'PASS',
 'viewport_widths':[1440,1280,1024,768,390],'motion_evidence':['motion_0.png','motion_1.png','motion_2.png'],
 'original_artifacts_unchanged':len(baseline),'original_html_unchanged':True,'scientific_backend_source_unchanged':True,
 'startup':startup,'raster_asset_bytes':sum(row['bytes'] for row in assets),'asset_reconstruction_limitations':browser['limitations'],
 'flattened_reference_used_as_home_background':False,'scientific_production_approval':False,'cloud_validated':False,
 'backup':'backups/phase03_before_visual','report':'docs/PHASE_03_GUI_IMPLEMENTATION_REPORT.md'}
(OUT/'final_verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
files=['components/fashion_home.py','frontend/home.html','frontend/navigation.html','frontend/css/home.css','frontend/js/home.js',
 'streamlit_app.py','components/common.py','views/home.py','frontend/css/tokens.css','tests/phase03_browser.mjs',
 'tests/test_phase03_visual.py','tests/phase03_finalize.py','docs/PHASE_03_GUI_IMPLEMENTATION_REPORT.md']
handoff='''# Phase 03 handoff — Lebsak 3andena

Implementation and browser verification complete, with documented source-asset fidelity limitations. Public brand is Lebsak 3andena; scientific internals remain TrendPilot. The exact flattened image is not used as a runtime background. Independent reconstructed assets cannot recover original hidden folds/ribbon pixels losslessly. Do not describe the result as pixel-identical.

Latest operation: tests/phase03_finalize.py. Evidence: docs/design_evidence/phase03/final_verification.json, five viewport screenshots, three motion frames, browser_results.json, startup_performance.json, regression_tests.log and reference_comparison.html. 74 regression tests, 3 standalone Home tests and real browser checks passed. All 44 original artifacts, original HTML and src/ scientific backend match prior hashes.

Backups: backups/phase03_before_visual/. New component: components/fashion_home.py, frontend/home.html/navigation.html/css/home.css/js/home.js and local assets. Shared navigation has no dashboard sidebar. Native fallback remains at page bottom; old components/launch.py is retained only for compatibility. App remains Python/Streamlit with no separate API server or Node build.

No task remains in Phase 03. Stop before Phase 04, await its scoped request. No cloud deployment, retraining or policy changes were done. Production approval is still FALSE. Do not assume a previous local test server/browser remains alive. Launch .venv/Scripts/python.exe -m streamlit run streamlit_app.py.
'''
(MEM/'SESSION_HANDOFF.md').write_text(handoff,encoding='utf-8')
(MEM/'CURRENT_TASK.md').write_text('# Current task\n\nPhase 03 implementation COMPLETE_WITH_DOCUMENTED_ASSET_LIMITATIONS. Checkpoints A–H complete: backups, asset reconstruction, composition, motion/depth/fabric, live navigation/thumbnails, editorial continuation/responsive layout, real browser comparison and regressions. See final verification/report. Do not begin Phase 04 without its request.\n',encoding='utf-8')
(MEM/'PROJECT_STATUS.md').write_text('# Persistent status\n\nPhases 00–02.5 preserved. Phase 03 layered Lebsak 3andena implementation complete with documented asset-fidelity limits. 74 regression tests, 3 fresh Home tests and five-width browser/motion checks passed. Original 44 artifacts, original HTML and all src backend files unchanged. Scientific approval FALSE; no cloud validation. Read root PROJECT_STATUS.md and docs/PHASE_03_GUI_IMPLEMENTATION_REPORT.md.\n',encoding='utf-8')
(MEM/'NEXT_STEPS.md').write_text('# Next steps\n\nAwait a scoped Phase 04 request. Preserve approved homepage composition, public brand, independent assets/motion wrappers, pause/reduced-motion behavior and live navigation. Exact original isolated assets/font could improve reconstruction fidelity if supplied later; do not claim unavailable source recovery. Keep original backend/default policies and explicit experimental warnings. Cloud/Linux and original ~1.5 GiB inference memory risks remain open.\n',encoding='utf-8')
for name,text in {
 'MASTER_PLAN.md':'\n\nPhase 03: A–H COMPLETE_WITH_DOCUMENTED_ASSET_LIMITATIONS. New public brand and approved layered reference, independent motion, responsive editorial sections and browser verification implemented. Next Phase 04 waits for instruction.\n',
 'CHANGELOG.md':'\n\nPhase 03: backed up existing UI; reconstructed eight local reference-based assets; bundled licensed fonts; implemented layered live Home, motion/pause/parallax/reduced-motion, shared horizontal brand navigation and live thumbnail selection; verified five browser widths, sequential motion and 74 regressions. Documented unavailable exact original layers.\n',
 'DECISIONS.md':'\n\nPhase 03: public branding becomes Lebsak 3andena; preserve internal scientific names. Use a supported v2 component with allowlisted route events, no frame-level Python callbacks, separate float/parallax wrappers and static public-asset caches. Local FontFace registration handles shadow DOM. Illustrative featured panel never pretends to be a model forecast. Lossless original asset recovery is not claimed.\n',
 'TEST_RESULTS.md':f'\n\nPhase 03: 74 regression tests PASS ({report["regression_seconds"]}s), 3 standalone Home tests PASS, browser five widths and independent motion/pause/reduced-motion/thumbnails/routes PASS. No new model imports/loads on Home. Original 44 artifact and HTML hashes and src backend source hashes PASS. Exact source-layer/pixel identity, full accessibility and cloud capacity were not verified.\n',
 'KNOWN_ISSUES.md':'\n\nPhase 03 visual limitation: independent garments, background and podium are reconstructed derivatives of a flattened source. Exact hidden folds, ribbon paths and original font are unavailable; no pixel-identical claim. Handwritten signature uses local Caveat. Some small illustrative mobile panel labels are intentionally compact; full assistive-technology audit remains future work. Scientific limitations remain unchanged.\n',
 'FILE_REGISTRY.md':'\n\nPhase 03 source/report files:\n'+''.join('- '+name+'\n' for name in files)+'\nAssets: frontend/assets/phase03/*.webp; frontend/assets/fonts/* font files/licenses. Evidence: docs/design_evidence/phase03/. Status/design/roadmap/README and memory were updated. Original source backups: backups/phase03_before_visual/.\n'
}.items():
    with (MEM/name).open('a',encoding='utf-8') as stream:stream.write(text)
with (MEM/'PROJECT_CONTEXT.md').open('a',encoding='utf-8') as stream:stream.write('\nPublic-facing brand is now Lebsak 3andena. TrendPilot remains the internal research/backend identity. Phase 03 source reference and limits are documented in its report.\n')
paths=[ROOT/p for p in files]
for folder in ['src','application','components','views','frontend','.project_memory']:
    paths.extend(p for p in (ROOT/folder).rglob('*') if p.is_file() and p.suffix in ['.py','.md','.css','.js','.html','.webp','.ttf','.txt'] and '__pycache__' not in p.parts)
paths.extend(ROOT/p for p in ['AGENTS.md','README.md','DESIGN_SYSTEM.md','PROJECT_STATUS.md','DEVELOPMENT_PLAN.md'])
checkpoint={'phase':'03','status':report['status'],'created_utc':datetime.now(timezone.utc).isoformat(),
 'last_operation':'tests/phase03_finalize.py','next_task':'Await scoped Phase 04 instruction','scientific_production_approval':False,
 'source_sha256':{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in set(paths)}}
(MEM/'CHECKPOINT.json').write_text(json.dumps(checkpoint,indent=2),encoding='utf-8')
(MEM/'checkpoints/phase03_implementation.json').write_text(json.dumps(checkpoint,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='startup'},indent=2))
