"""Finalize evidence only after actual completed verification."""
from pathlib import Path
from hashlib import sha256
from datetime import datetime,timezone
import json,re

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/design_evidence/phase04'
log=(OUT/'verified_tests.log').read_text(encoding='utf-8',errors='replace')
match=re.search(r'Ran (\d+) tests in ([\d.]+)s\s+OK\s*$',log)
if not match:raise SystemExit('Final tests have not completed successfully; do not finalize.')
browser=json.loads((OUT/'browser_results.json').read_text())
if browser['status']!='PASS':raise SystemExit('Browser verification did not pass.')
hashes=json.loads((OUT/'original_artifact_hashes.json').read_text())
assert len(hashes)==44
assert all(sha256((ROOT/name).read_bytes()).hexdigest()==digest for name,digest in hashes.items())
backup=ROOT/'backups/phase04_before_product_intelligence'
for name in ['frontend/home.html','frontend/css/home.css','frontend/js/home.js']:
    assert (ROOT/name).read_bytes()==(backup/name).read_bytes(),name
summary={'status':'PASS','tests':int(match[1]),'failures':0,'test_seconds':float(match[2]),
         'browser':browser,'original_artifacts_unchanged':44,'scientific_production_approved':False,
         'cloud_deployment_verified':False,'baseline_tests':74,'baseline_seconds':33.052,
         'commands':['.venv/Scripts/python.exe -m unittest discover -s tests -p test_phase0*_*.py -v',
                     'node tests/phase04_browser.mjs','.venv/Scripts/python.exe tests/phase04_audit.py']}
(OUT/'test_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
extensions={'.py','.md','.html','.css','.js','.mjs','.json'}
changes={'created':[],'modified':[]}
for folder in ['src','application','components','views','frontend','.project_memory']:
    for file in (ROOT/folder).rglob('*'):
        if file.is_file() and file.suffix in extensions:
            rel=file.relative_to(ROOT);prior=backup/rel
            if not prior.exists():changes['created'].append(rel.as_posix())
            elif prior.read_bytes()!=file.read_bytes():changes['modified'].append(rel.as_posix())
for file in list(ROOT.glob('*.md'))+[ROOT/'.gitignore']+list((ROOT/'tests').glob('*.py'))+list((ROOT/'tests').glob('*.mjs'))+[ROOT/'docs/PHASE_04_PRODUCT_INTELLIGENCE_REPORT.md']:
    prior=backup/file.relative_to(ROOT)
    if not prior.exists():changes['created'].append(file.relative_to(ROOT).as_posix())
    elif prior.read_bytes()!=file.read_bytes():changes['modified'].append(file.relative_to(ROOT).as_posix())
changes['evidence_directories']=['docs/design_evidence/phase04','tests/phase01','tests/phase02','tests/phase025','tests/phase03']
text=f'''# Phase 04 — completed

Discover Products/details, Add Product, supplementary Visual Feature Intelligence, local product/analysis/scenario storage and twelve-route integration are implemented. Approved Home preserved. {summary['tests']}/{summary['tests']} automated tests passed in {summary['test_seconds']}s; real browser upload/visual/save/forecast and mobile overflow checks passed. All 44 original artifact hashes match. No dependency installation, external upload or model training. Scientific production approval FALSE. Cloud deployment NOT verified.

Evidence: docs/design_evidence/phase04/test_summary.json, verified_tests.log, browser_results.json, catalog_performance_audit.json and actual screenshots. Report: docs/PHASE_04_PRODUCT_INTELLIGENCE_REPORT.md. Backup: backups/phase04_before_product_intelligence/. Launch: .venv\\Scripts\\python.exe -m streamlit run streamlit_app.py

Known limits: no packaged article photos or verified redistribution rights; 131 catalog labels versus 118 classifier categories; no garment segmentation/material classifier; descriptors are image observations only; local shared unauthenticated workspace, no cloud durability guarantee; full inference memory remains a cloud risk. Full collection management Phase 09. Standalone similarity/self-exclusion and restricted-versus-unrestricted evidence separation Phase 05 remain unimplemented by design.

Last successful operation: final real-model regression suite and browser evidence verification. Phase 04 complete; STOP before Phase 05. Do not repeat completed work. Await next scoped instruction.
'''
for name in ['PROJECT_STATUS.md','.project_memory/PROJECT_STATUS.md','.project_memory/SESSION_HANDOFF.md','.project_memory/CURRENT_TASK.md','.project_memory/NEXT_STEPS.md']:
    (ROOT/name).write_text(text,encoding='utf-8')
for name in ['TEST_RESULTS.md','KNOWN_ISSUES.md','PROJECT_CONTEXT.md','FILE_REGISTRY.md','CHANGELOG.md','DECISIONS.md']:
    with (ROOT/'.project_memory'/name).open('a',encoding='utf-8') as stream:stream.write('\n\n'+text)
checkpoint={'phase':'04','status':'COMPLETE_WITH_DOCUMENTED_LIMITATIONS','created_utc':datetime.now(timezone.utc).isoformat(),
 'checkpoints':{letter:'COMPLETE' for letter in 'ABCDEFGH'},'last_operation':'tests/phase04_finalize.py',
 'next_task':'STOP before Phase 05; await scoped authorization','tests':summary,'backup':str(backup.relative_to(ROOT)),
 'scientific_production_approval':False}
checkpoint['source_sha256']={name:sha256((ROOT/name).read_bytes()).hexdigest() for name in changes['created']+changes['modified'] if Path(name).suffix in {'.py','.css','.js','.html','.mjs'}}
for filename in ['CHECKPOINT.json','checkpoints/phase04_complete.json']:
    (ROOT/'.project_memory'/filename).write_text(json.dumps(checkpoint,indent=2),encoding='utf-8')
for file in list((ROOT/'.project_memory').rglob('*.md'))+list((ROOT/'.project_memory').rglob('*.json'))+[ROOT/'PROJECT_STATUS.md']:
    rel=file.relative_to(ROOT);prior=backup/rel;key='modified' if prior.exists() else 'created'
    if (not prior.exists() or prior.read_bytes()!=file.read_bytes()) and rel.as_posix() not in changes[key]:changes[key].append(rel.as_posix())
(OUT/'file_changes.json').write_text(json.dumps(changes,indent=2),encoding='utf-8')
actual=json.loads((ROOT/'tests/phase02/end_to_end_test_results.json').read_text(encoding='utf-8'))['actual_reference_result']
(OUT/'reference_prediction.json').write_text(json.dumps(actual,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
