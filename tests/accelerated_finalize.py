"""Final authorized-phase evidence, source reconciliation and resume handoff."""
from pathlib import Path
from hashlib import sha256
from datetime import datetime,timezone
import json,re,shutil

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/design_evidence/phase09'
log=(OUT/'full_regression_tests.log').read_text(encoding='utf-8',errors='replace')
match=re.search(r'Ran (\d+) tests in ([\d.]+)s\s+OK\s*$',log)
if not match:raise SystemExit('Full suite has not completed successfully. Do not finalize.')
browser={phase:json.loads((ROOT/'docs/design_evidence'/('phase'+phase)/'browser_results.json').read_text()) for phase in ['06','07','08','09']}
extra={name:json.loads((OUT/name).read_text()) for name in ['restart_verification.json','lifecycle_browser_results.json']}
assert all(result['status']=='PASS' for result in list(browser.values())+list(extra.values()))
hashes=json.loads((ROOT/'docs/design_evidence/phase04/original_artifact_hashes.json').read_text())
assert len(hashes)==44
for name,digest in hashes.items():assert sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
backup=ROOT/'backups/accelerated_06_09_before_changes'
assert (ROOT/'frontend/home.html').read_bytes()==(backup/'frontend/home.html').read_bytes()
for p in (backup/'frontend/assets').rglob('*'):
    if p.is_file():assert (ROOT/p.relative_to(backup)).read_bytes()==p.read_bytes(),str(p)
summary={'status':'PASS','completed_phases':['06','07','08','09'],'total_tests':int(match[1]),'failures':0,
 'total_test_seconds':float(match[2]),'original_artifact_hashes_unchanged':44,'browser':browser,'additional_browser_verification':extra,
 'scientific_production_approval':False,'cloud_deployment_verified':False,'dependencies_installed':False,
 'reference_point_forecast':json.loads((ROOT/'docs/design_evidence/phase06/reference_prediction.json').read_text())['forecast']['expected_demand'],
 'experimental_reference':{'interval':[0,19],'order_quantity':3,'provenance':'Actual backend assertions in tests/test_accelerated_experience.py and existing Phase 02.5 scientific regressions'},
 'completed_utc':datetime.now(timezone.utc).isoformat()}
(OUT/'consolidated_test_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
next_task='Next authorized task: Resume Phase 05 and integrate the Kaggle historical thumbnail package into Discover Products and Similar Products.'
status=f'''# Phases 06–09 completed

Approved Home composition/assets preserved. Actual-stage Product Intelligence and interactive Forecast Results; three-strategy live Inventory Studio; separate Product Insights and sourced Research; Collection and immutable Analyses archive implemented. Discover temporarily Coming Soon; its implementation and all saved similarity evidence remain intact.

Final complete suite: {match[1]}/{match[1]} passed, {match[2]} seconds. All 44 original artifact hashes match. Real browser evidence exists for every phase, including mobile, all inventory modes, local create/edit/confirmed removal, and actual application-process restart/reopened forecast without Processing. Reports docs/PHASE_06_FORECAST_EXPERIENCE_REPORT.md, PHASE_07_INVENTORY_STUDIO_REPORT.md, PHASE_08_INSIGHTS_REPORT.md and PHASE_09_WORKSPACE_REPORT.md. Consolidated evidence docs/design_evidence/phase09/consolidated_test_summary.json.

Storage schema v2 is additive. Existing creation dates remain unknown; new products receive creation timestamps. Removal is confirmed soft deletion, retaining analysis/scenario/image history. Reopening/resaving old analyses must not roll back current product edits. Storage remains local, unauthenticated and shared by the installation. Scientific production approval FALSE, 2/6 retrospective checks, no external validation or Cloud verification. Historical thumbnail package still absent. No retraining, dependency installation or external upload.

Backup backups/accelerated_06_09_before_changes/. Launch .venv\\Scripts\\python.exe -m streamlit run streamlit_app.py. Local verification server stopped after browser testing; use this command to launch.

{next_task}

Do not begin Phase 10, 11 or 12. Phase 05 integration requires the actual optimized article-ID thumbnail package; do not download or guess photographs. Continue from this checkpoint without repeating completed phases.
'''
for name in ['PROJECT_STATUS.md','.project_memory/SESSION_HANDOFF.md','.project_memory/CURRENT_TASK.md','.project_memory/PROJECT_STATUS.md','.project_memory/NEXT_STEPS.md']:
    (ROOT/name).write_text(status,encoding='utf-8')
plan=(ROOT/'.project_memory/MASTER_PLAN.md').read_text(encoding='utf-8')
plan=plan.replace('Completed: 00, 01, 02, 02.5, 03, 04.','Completed: 00, 01, 02, 02.5, 03, 04, 06, 07, 08, 09.').replace('Active: Phase 06 → Phase 07 → Phase 08 → Phase 09 → Resume Phase 05 → Phase 10 → Phase 11 → Phase 12.','Next: Resume Phase 05 when the Kaggle thumbnail package is available. Completed execution order: 06 → 07 → 08 → 09. Later: 10 → 11 → 12 (not begun).')
(ROOT/'.project_memory/MASTER_PLAN.md').write_text(plan,encoding='utf-8')
with (ROOT/'DEVELOPMENT_PLAN.md').open('a',encoding='utf-8') as stream:stream.write('\n\n'+status)
for name in ['TEST_RESULTS.md','KNOWN_ISSUES.md','FILE_REGISTRY.md','CHANGELOG.md','DECISIONS.md','PROJECT_CONTEXT.md']:
    with (ROOT/'.project_memory'/name).open('a',encoding='utf-8') as stream:stream.write('\n\n'+status)
checkpoint={'phase':'09','status':'COMPLETE_WITH_DOCUMENTED_LIMITATIONS','completed_phases':['06','07','08','09'],
 'last_operation':'tests/accelerated_finalize.py','next_task':next_task,'scientific_production_approval':False,
 'evidence':'docs/design_evidence/phase09/consolidated_test_summary.json','backup':'backups/accelerated_06_09_before_changes',
 'completed_utc':summary['completed_utc'],'tests':{'passed':int(match[1]),'seconds':float(match[2])}}
changes={'created':[],'modified':[],'evidence_directories':['docs/design_evidence/phase06','docs/design_evidence/phase07','docs/design_evidence/phase08','docs/design_evidence/phase09'],
 'private_storage':'workspace_data (additively migrated, never exported)','original_artifact_hashes_unchanged':44}
files=[]
for folder in ['src','application','components','views','frontend','.project_memory']:
    files += [p for p in (ROOT/folder).rglob('*') if p.is_file() and p.suffix in {'.py','.md','.json','.html','.css','.js','.mjs'}]
files+=list(ROOT.glob('*.md'))+list((ROOT/'tests').glob('*.py'))+list((ROOT/'tests').glob('*.mjs'))
files+=[ROOT/'streamlit_app.py']+list((ROOT/'docs').glob('PHASE_0[6789]*REPORT.md'))
for file in files:
    rel=file.relative_to(ROOT);prior=backup/rel
    if not prior.exists():changes['created'].append(rel.as_posix())
    elif prior.read_bytes()!=file.read_bytes():changes['modified'].append(rel.as_posix())
checkpoint['source_sha256']={name:sha256((ROOT/name).read_bytes()).hexdigest() for name in changes['created']+changes['modified'] if Path(name).suffix in {'.py','.css','.js','.html','.mjs'}}
for name in ['CHECKPOINT.json','checkpoints/phase09_complete.json']:(ROOT/'.project_memory'/name).write_text(json.dumps(checkpoint,indent=2),encoding='utf-8')
changes['created'].append('.project_memory/checkpoints/phase09_complete.json')
(OUT/'file_changes.json').write_text(json.dumps(changes,indent=2),encoding='utf-8')
with (ROOT/'docs/PHASE_09_WORKSPACE_REPORT.md').open('a',encoding='utf-8') as stream:stream.write(f'\n\nFinal combined verification: **{match[1]}/{match[1]} passed in {match[2]} seconds**. All 44 original artifact hashes match. All phase browser checks, actual restart and local product lifecycle checks passed. Final evidence: consolidated_test_summary.json.\n')
shutil.copy2(OUT/'forecast_reopened_after_restart.png',ROOT/'docs/design_evidence/phase06/forecast_final_reopened.png')
print(json.dumps({'tests_passed':int(match[1]),'seconds':float(match[2]),'artifacts_unchanged':44,'next_task':next_task},indent=2))
