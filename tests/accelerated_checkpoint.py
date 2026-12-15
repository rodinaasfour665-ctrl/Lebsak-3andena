"""Persist a truthful numbered phase checkpoint after test/browser verification."""
import sys,json,re
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
phase=sys.argv[1];out=ROOT/'docs/design_evidence'/('phase'+phase)
log=(out/'tests.log').read_text(encoding='utf-8',errors='replace')
m=re.search(r'Ran (\d+) tests in ([\d.]+)s\s+OK\s*$',log)
if not m:raise SystemExit('Phase tests are incomplete or failed')
browser=json.loads((out/'browser_results.json').read_text())
if browser['status']!='PASS':raise SystemExit('Browser verification failed')
summary={'phase':phase,'status':'COMPLETE_WITH_DOCUMENTED_LIMITATIONS','tests':int(m[1]),'test_seconds':float(m[2]),'browser':browser,
 'scientific_production_approval':False,'cloud_deployment_verified':False,'completed_utc':datetime.now(timezone.utc).isoformat(),
 'backup':'backups/accelerated_06_09_before_changes','next_task':{'06':'Phase 07 Inventory Studio','07':'Phase 08 Product Insights and Research','08':'Phase 09 Collection and Analyses','09':'Resume Phase 05 and integrate the Kaggle historical thumbnail package into Discover Products and Similar Products.'}[phase]}
(out/'test_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
for name in ['CHECKPOINT.json','checkpoints/phase'+phase+'_complete.json']:(ROOT/'.project_memory'/name).write_text(json.dumps(summary,indent=2),encoding='utf-8')
text=f"# Phase {phase} verified checkpoint\n\n{m[1]} focused tests passed in {m[2]}s; actual browser checks passed. Evidence {out.relative_to(ROOT)}. Next task: {summary['next_task']}. Preserve Home, original artifacts and scientific approval FALSE. Backup {summary['backup']}.\n"
for name in ['CURRENT_TASK.md','SESSION_HANDOFF.md','PROJECT_STATUS.md','NEXT_STEPS.md']:(ROOT/'.project_memory'/name).write_text(text,encoding='utf-8')
print(json.dumps(summary,indent=2))
