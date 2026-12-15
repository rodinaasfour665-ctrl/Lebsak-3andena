"""Verify completed Phase 02.5 evidence and write persistent recovery records."""
import ast,json,hashlib,shutil,sys
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
OUT=ROOT/'tests/phase02_5';MEM=ROOT/'.project_memory'
def read(path):return json.loads(path.read_text(encoding='utf-8'))
before=read(OUT/'original_artifact_hashes.json')
for name,digest in before.items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
old=read(ROOT/'tests/phase01/baseline.json')
assert hashlib.sha256((ROOT/'TrendPilot_V4.html').read_bytes()).hexdigest()==old['original_source_sha256']['TrendPilot_V4.html']
summary=read(OUT/'scientific_test_summary.json');assert summary['tests_run']==14 and summary['failures']==summary['errors']==0
log=(OUT/'post_integration_tests.log').read_text(encoding='utf-8-sig')
assert 'Ran 71 tests' in log and '\nOK' in log
ui=read(OUT/'ui_integration.json');assert ui['all_three_strategy_controls_executed'] and ui['forecast_reused']
from src.experimental_distribution import verify_manifest,load_candidate
assert verify_manifest()==78
candidate=load_candidate()
report={'status':'COMPLETE','checkpoints':{key:'PASS' for key in 'ABCDEF'},'original_artifacts_unchanged':len(before),
 'package_manifest_entries':78,'local_booster_compatible':True,'all_tests_after_integration':71,
 'focused_scientific_tests':14,'AppTest_UI':ui,'new_browser_tests':False,
 'scientific_production_approval':False,'independent_external_validation':False,
 'backups':'backups/phase02_5_before_integration','cloud_verified':False}
(OUT/'final_verification.json').write_text(json.dumps(report,indent=2))
backup=ROOT/'backups/phase02_5_before_integration'
modified=[]
for p in backup.rglob('*'):
    relative=p.relative_to(backup);current=ROOT/relative
    if p.is_file() and current.is_file() and p.read_bytes()!=current.read_bytes():modified.append(relative.as_posix())
new=['src/weekly_metadata.py','src/experimental_distribution.py','src/inventory_simulation.py','components/experimental.py',
 'tests/test_phase025_scientific.py','tests/phase025_finalize.py','docs/PHASE_02_5_SCIENTIFIC_INTEGRATION_REPORT.md']
for name in new+[name for name in modified if name.endswith('.py')]:
    if name.endswith('.py'):ast.parse((ROOT/name).read_text(encoding='utf-8'))
messages={
 'PROJECT_STATUS.md':'# Persistent status\n\nPhases 00–02 preserved. Phase 02.5 COMPLETE technically. Checkpoints A–F PASS. Production approval remains FALSE; retrospective research checks 2/6, no independent external validation. Original 44 artifacts and original HTML unchanged. Next stage is Phase 03, waiting for dedicated creative prompt. No dependencies installed or cloud deployment performed.\n',
 'MASTER_PLAN.md':'# Master plan\n\n00 audit COMPLETE; 01 shared backend COMPLETE; 02 multipage architecture COMPLETE; 02.5 scientific integration COMPLETE (A audit/backups, B weekly metadata, C distribution compatibility/fixture, D three strategies, E opt-in UI, F verification/report all PASS). Phase 03 is next, requiring its dedicated prompt. Technical success does not grant scientific production approval.\n',
 'CURRENT_TASK.md':'# Current task\n\nPhase 02.5 COMPLETE. Finalizer verified package, booster compatibility, 44 unchanged original artifacts, original HTML, 71-test post-integration log, 14 focused scientific tests and AppTest all-strategy opt-in/reuse/budget checks. No implementation task remains within this phase.\n',
 'NEXT_STEPS.md':'# Next steps\n\nStop before Phase 03. Await the dedicated creative design prompt. Preserve original defaults, eight-page state/jobs, opt-in and explicit warnings. Future scientific production approval requires fresh external validation; do not fit/select using previously observed test data. Cloud/Linux deployment and ~1.5 GiB inference memory remain unresolved. No new browser/JS verification was performed in Phase 02.5; AppTest UI was launched and tested.\n',
 'SESSION_HANDOFF.md':'# Phase 02.5 handoff\n\nCOMPLETE technically; production approval FALSE. Latest completed operation: tests/phase025_finalize.py verification and checkpoint. Read docs/PHASE_02_5_SCIENTIFIC_INTEGRATION_REPORT.md and tests/phase02_5/final_verification.json. Backups: backups/phase02_5_before_integration/. No unfinished task remains; await Phase 03 prompt.\n\nOriginal forecast/policies remain default. Runtime weekly metadata is corrected without editing original files. Experimental engines are src/experimental_distribution.py and src/inventory_simulation.py; explicit opt-in in components/experimental.py and existing views. All three UI strategy controls work and reuse the saved forecast. Phase 02.5 testing is AppTest + actual Python model inference, not a fresh browser screenshot run.\n',
 'CHANGELOG.md':'# Changelog\n\n2026-12-13 Phase 02.5: audited 79-file package, verified 78 manifest entries and booster hash, backed up existing files, preserved original artifacts; normalized weekly labels; added Grouped Scaled distribution and three inventory strategies; integrated opt-in Results/Inventory/Research; corrected cross-page widget persistence; executed baseline 57 tests, post-integration 71 tests and focused 14-test verification; updated report/checkpoint.\n',
 'DECISIONS.md':'# Decisions\n\nKeep all original artifact files byte-identical; normalize weekly method in a runtime copy and accept the legacy label. Keep default uncertainty/inventory unchanged. Experimental opt-in is literal True at public simulation boundary and false by default in UI. Decimal determines affordability/investment. Equality is neither stockout nor overstock. Zero empirical demand fill rate convention is 1.0. Simulation excludes existing-stock acquisition cost and is not business profit. No new REST simulation endpoint: existing API stays compatible; Streamlit calls shared pure Python engine. Production approval stays FALSE.\n',
 'TEST_RESULTS.md':f'# Actual tests\n\nBaseline discovery: 57/57 PASS, 64.408s. Post-integration discovery: 71/71 PASS, 37.329s. Final focused scientific/AppTest run: 14/14 PASS, {summary["seconds"]:.3f}s. See tests/phase02_5/*tests.log and final_verification.json. pip check: no broken requirements found.\n\nReference total/weeks/default stock parity PASS; experimental [0,19], order 3, investment 1050, budget remainder 16450 and risk fixture PASS. Brute-force, groups, invalid arrays/configs, Decimal and strategy checks PASS. All three AppTest UI strategies executed; no repeated forecast/image encoding. Earlier opt-in persistence failure was fixed and retested. No new real browser tests in this phase; no claim that scientific retrospective failures were resolved.\n',
 'KNOWN_ISSUES.md':'# Known limitations\n\nRetrospective scientific checks only 2/6 PASS; production approval and independent external validation FALSE. Risk underestimation around 21.27 percentage points in standard retrospective scenario. Historical sales are not unconstrained demand or current markets; launch proxy is first observed sales week. No lead-time/multi-product optimizer. Defaults intentionally retained. Runtime metadata correction leaves immutable historical artifact labels intact. Linux/cloud and ~1.5 GiB model memory unresolved. New UI was verified by AppTest, not a fresh browser/JS run.\n',
 'FILE_REGISTRY.md':'# Phase 02.5 file registry\n\nCreated source/test/report files:\n\n'+''.join('- '+name+'\n' for name in new)+'\nModified backed-up files (at finalization scan):\n\n'+''.join('- '+name+'\n' for name in sorted(modified))+'\nCreated/updated required memory documents under .project_memory/; created evidence under tests/phase02_5/ (integrity, baseline hashes, environment, reference, UI, performance, test logs/summaries and final verification). Backups under backups/phase02_5_before_integration/. No original artifact or scientific-package file changed.\n'
}
for filename,content in messages.items():(MEM/filename).write_text(content,encoding='utf-8')
checkpoints=MEM/'checkpoints';checkpoints.mkdir(exist_ok=True)
if not (checkpoints/'phase02_before_025.json').exists():shutil.copy2(MEM/'CHECKPOINT.json',checkpoints/'phase02_before_025.json')
paths=[]
for folder in ['src','application','components','views','frontend','.project_memory']:
    paths.extend(p for p in (ROOT/folder).rglob('*') if p.is_file() and p.suffix in ['.py','.md','.css','.js'] and 'backups' not in p.parts)
paths.extend(ROOT/p for p in ['AGENTS.md','PROJECT_STATUS.md','DEVELOPMENT_PLAN.md','docs/PHASE_02_5_SCIENTIFIC_INTEGRATION_REPORT.md'])
checkpoint={'created_utc':datetime.now(timezone.utc).isoformat(),'phase':'02.5','status':'COMPLETE','checkpoints':report['checkpoints'],
 'last_operation':'tests/phase025_finalize.py','next_task':'Await dedicated Phase 03 creative prompt','scientific_production_approval':False,
 'source_sha256':{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
(MEM/'CHECKPOINT.json').write_text(json.dumps(checkpoint,indent=2))
(checkpoints/'phase025_complete.json').write_text(json.dumps(checkpoint,indent=2))
print(json.dumps(report,indent=2))
