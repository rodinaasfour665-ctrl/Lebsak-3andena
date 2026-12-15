"""Complete Phase 05 only from successful actual tests and browser evidence."""
from pathlib import Path
from hashlib import sha256
from datetime import datetime,timezone
import json,re,sqlite3,os
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/design_evidence/phase05';BACKUP=ROOT/'backups/phase05_before_integration'
log=(OUT/'final_test_suite.log').read_text(encoding='utf-8',errors='replace')
match=re.search(r'Ran (\d+) tests in ([\d.]+)s\s+OK\s*$',log)
if not match:raise SystemExit('Final test suite has not completed successfully')
archive=json.loads((OUT/'archive_verification.json').read_text());browser=json.loads((OUT/'browser_results.json').read_text())
sales=json.loads((OUT/'historical_sales_browser.json').read_text());reference=json.loads((OUT/'reference_prediction.json').read_text())
assert all(item['status']=='PASS' for item in [archive,browser,sales,reference])
assert all(browser['checks'].values()) and sales['mobile_no_overflow']
hashes=json.loads((ROOT/'docs/design_evidence/phase04/original_artifact_hashes.json').read_text())
for name,digest in hashes.items():assert sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
assert (ROOT/'frontend/home.html').read_bytes()==(BACKUP/'frontend/home.html').read_bytes()
def tables(path):
    result={}
    with sqlite3.connect(path) as db:
        for table in ['products','analyses','visual_results','scenarios']:
            rows=db.execute('SELECT * FROM '+table).fetchall()
            encoded=json.dumps(sorted(rows,key=lambda row:json.dumps(row,default=str)),default=str,ensure_ascii=False)
            result[table]={'rows':len(rows),'content_sha256':sha256(encoded.encode()).hexdigest()}
    return result
database=tables(ROOT/'workspace_data/workspace.sqlite3');before=tables(BACKUP/'workspace_data/workspace.sqlite3')
assert database==before,'Existing workspace rows changed unexpectedly'
(OUT/'workspace_data_preservation.json').write_text(json.dumps({'status':'PASS','tables':database,'matches_preintegration_backup':True},indent=2),encoding='utf-8')
count=sum(len(files) for _,_,files in os.walk(ROOT/'assets/historical_catalog/catalog_images'))
assert count==105100 and not (ROOT/'assets/.historical_catalog_extracting').exists()
summary={'phase':'05','status':'COMPLETE_WITH_DOCUMENTED_LIMITATIONS','tests_passed':int(match[1]),'failures':0,
 'test_seconds':float(match[2]),'baseline_tests':98,'baseline_seconds':37.942,'archive':archive,'browser':browser,
 'historical_sales_chart':sales,'original_artifacts_preserved':len(hashes),'existing_workspace_preserved':True,
 'thumbnail_files_in_single_extracted_collection':count,'scientific_production_approval':False,
 'cloud_deployment_verified':False,'image_redistribution_rights_verified':False,
 'reference_forecast':reference['actual_result']['forecast']['expected_demand'],
 'reference_experimental_interval':reference['experimental_distribution']['prediction_interval'],
 'reference_order_quantity':reference['actual_inventory_scenario']['order_quantity'],
 'completed_utc':datetime.now(timezone.utc).isoformat()}
(OUT/'test_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
status=f'''# Phase 05 completed — historical image integration

Phases 00–09 (including 02.5) preserved/completed. ZIP SHA-256 exactly verified; 105105 CRC entries, all 105542 catalog IDs, 105100 thumbnail paths/sizes/hashes/WebP headers verified; 442 originals missing. Single extracted collection assets/historical_catalog/, no duplicate staging copy. Coverage 99.58120937636201%. Local-only; redistribution rights unverified. Export report archive_verified=false preserved; independent verification docs/design_evidence/phase05/archive_verification.json.

Discover/details active with actual photos and observed-sales charts. Standalone image-only/free-text/multimodal retrieval works without forecasting, with shared mmaps and session-private queries. Equal-score standalone ties use aligned catalog order. Separate exact saved forecast evidence preserves temporal/maturity restrictions, neighbor order and scores; product A/B and reopened snapshots verified. Shared image resolver used throughout historical views, Results and Insights. Home and existing SQLite rows preserved.

Final {match[1]}/{match[1]} tests passed in {match[2]}s. Actual desktop/mobile browser screenshots inspected, all checks passed. All 44 original artifact hashes match. Fresh reference forecast 5.685413180477759, weekly values, 437/594 features, experimental [0,19] and economic order3 under original scenario verified using real models. No model training, dependency installation, external upload or deployment.

Report docs/PHASE_05_FINAL_INTEGRATION_REPORT.md. Evidence docs/design_evidence/phase05/. Backup backups/phase05_before_integration/ (source/docs/checkpoints plus consistent SQLite copy, no duplicate thumbnails). Launch .venv\\Scripts\\python.exe -m streamlit run streamlit_app.py.

Remaining: missing 442 photos, some missing mature sales profiles, modality-fallback score calibration limits, image redistribution rights, authenticated multi-user/cloud persistence and Cloud resource constraints. Scientific production approval FALSE, experimental retrospective acceptance still 2/6. Current Windows encoder+retrieval peak was about 1.34 GiB; no Cloud memory validation.

STOP before Phase 10. Next planned phase: Phase 10 motion/UX/responsiveness polish, requiring a new user instruction. Do not repeat completed Phase 05 or re-extract the package on resume.
'''
for name in ['PROJECT_STATUS.md','.project_memory/SESSION_HANDOFF.md','.project_memory/CURRENT_TASK.md','.project_memory/PROJECT_STATUS.md','.project_memory/NEXT_STEPS.md']:(ROOT/name).write_text(status,encoding='utf-8')
master='''# Master plan — completed through Phase 09

Completed: Phase 00 audit; 01 backend; 02 architecture; 02.5 scientific integration; 03 approved Home; 04 product/visual intelligence; 06 forecast; 07 inventory; 08 product/research insights; 09 collection/archive; then resumed 05 historical photos and independent/linked Similar Products.

Phase 05 is now complete. Discover is active; the exact-ID thumbnail package is integrated locally and kept out of Git. Saved forecast evidence remains distinct from unrestricted standalone retrieval. Do not re-extract or duplicate the image collection. Scientific production approval FALSE.

Next planned: 10 motion/UX/responsiveness polish → 11 full system acceptance → 12 deployment. These phases were not started and require new authorization. Image redistribution rights and Linux/Cloud provisioning/memory remain unresolved.
'''
(ROOT/'.project_memory/MASTER_PLAN.md').write_text(master,encoding='utf-8')
with (ROOT/'DEVELOPMENT_PLAN.md').open('a',encoding='utf-8') as stream:stream.write('\n\n'+master+'\n'+status)
for name in ['TEST_RESULTS.md','KNOWN_ISSUES.md','CHANGELOG.md','DECISIONS.md','PROJECT_CONTEXT.md','FILE_REGISTRY.md']:
    with (ROOT/'.project_memory'/name).open('a',encoding='utf-8') as stream:stream.write('\n\n'+status)
changes={'created':[],'modified':[],'local_image_package':'assets/historical_catalog (105100 photos; excluded from Git; not duplicated)',
 'evidence_directory':'docs/design_evidence/phase05','original_artifact_hashes_preserved':44,'workspace_rows_preserved':True}
files=[]
for folder in ['src','application','components','views','frontend','.project_memory']:
    files += [p for p in (ROOT/folder).rglob('*') if p.is_file() and p.suffix in {'.py','.md','.json','.css','.html','.js','.mjs'}]
files+=list(ROOT.glob('*.md'))+[ROOT/'.gitignore']+list((ROOT/'tests').glob('*.py'))+list((ROOT/'tests').glob('*.mjs'))+[ROOT/'docs/PHASE_05_FINAL_INTEGRATION_REPORT.md']
for file in files:
    rel=file.relative_to(ROOT);prior=BACKUP/rel
    if not prior.exists():changes['created'].append(rel.as_posix())
    elif prior.read_bytes()!=file.read_bytes():changes['modified'].append(rel.as_posix())
checkpoint={'phase':'05','status':'COMPLETE_WITH_DOCUMENTED_LIMITATIONS','last_operation':'tests/phase05_finalize.py',
 'next_task':'STOP before Phase 10; await new instruction','tests_passed':int(match[1]),'evidence':'docs/design_evidence/phase05/test_summary.json',
 'scientific_production_approval':False,'backup':'backups/phase05_before_integration','completed_utc':summary['completed_utc'],
 'source_sha256':{name:sha256((ROOT/name).read_bytes()).hexdigest() for name in changes['created']+changes['modified'] if Path(name).suffix in {'.py','.css','.html','.js','.mjs'}}}
for name in ['CHECKPOINT.json','checkpoints/phase05_complete.json']:(ROOT/'.project_memory'/name).write_text(json.dumps(checkpoint,indent=2),encoding='utf-8')
changes['created'].append('.project_memory/checkpoints/phase05_complete.json')
(OUT/'file_changes.json').write_text(json.dumps(changes,indent=2),encoding='utf-8')
with (ROOT/'docs/PHASE_05_FINAL_INTEGRATION_REPORT.md').open('a',encoding='utf-8') as stream:stream.write(f'\n\nFinal actual result: **{match[1]}/{match[1]} tests passed in {match[2]} seconds**. All browser checks passed, all 44 artifacts match and every existing workspace table matches the pre-integration SQLite backup.\n')
print(json.dumps({'tests_passed':int(match[1]),'seconds':float(match[2]),'thumbnails':count,'workspace_preserved':True,'status':'COMPLETE'},indent=2))
