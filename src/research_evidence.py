"""Read-only scientific provenance, independent of inference resources."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PACKAGE=ROOT/'updates/TrendPilot_Section7_Update/TrendPilot_Section7_Update'

def read_json(relative):
    return json.loads((ROOT/relative).read_text(encoding='utf-8'))

def facts():
    return {'classifier':read_json('artifacts/product_classification/classification_test_report.json'),
            'release':json.loads((PACKAGE/'SCIENTIFIC_RELEASE_REPORT.json').read_text(encoding='utf-8'))}

def inventory():
    return [p for folder in [ROOT/'research_insights',PACKAGE/'research_evidence',ROOT/'artifacts/product_classification']
            for p in sorted(folder.rglob('*')) if p.is_file() and p.suffix in {'.json','.csv','.png'}]
