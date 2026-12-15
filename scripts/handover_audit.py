"""Local packaging inventory and conservative source selection. Never publishes."""
from pathlib import Path
from collections import defaultdict,Counter
import os,csv,json,hashlib,re,sys,subprocess,shutil

ROOT=Path(__file__).resolve().parents[1]
AUDIT=ROOT/'docs/handover/local_audit'
SECTION='updates/TrendPilot_Section7_Update/TrendPilot_Section7_Update'
SECRET=re.compile(r'(?:ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{35,}|hf_[A-Za-z0-9]{30,}|sk-(?:proj-)?[A-Za-z0-9_-]{32,}|AKIA[0-9A-Z]{16}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----)')
PUBLIC_ROOTS={'src','application','components','views','frontend','scripts','notebooks','.project_memory','.streamlit','.github'}
TEXT={'.py','.md','.json','.html','.css','.js','.mjs','.toml','.txt','.ps1','.bat','.yml','.yaml','.csv'}
MANDATORY_RESEARCH={'research_insights/person1_fusion_outputs/pca_summary.csv',
 'research_insights/person4_regression_outputs/optimized_full_model_comparison.csv',
 'research_insights/person4_regression_outputs/final_model/transformed_feature_names.json'}

def sha(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()

def classify(path):
    p=Path(path);parts=p.parts;top=parts[0];lower=p.name.lower()
    if top=='.git':return 'git_metadata','EXCLUDE','Git internals; inspect tracked/history separately'
    if top=='.venv':return 'environment','EXCLUDE','Recreate from verified lock, never commit environment'
    if '__pycache__' in parts or p.suffix in {'.pyc','.pyo'}:return 'cache','EXCLUDE','Generated Python cache'
    if top in {'backups','distribution'}:return top,'EXCLUDE','Local-only backups or generated handover copies'
    if top=='workspace_data' or p.suffix.lower() in {'.sqlite','.sqlite3','.db'}:return 'private_workspace','EXCLUDE_PRIVATE','Personal uploads and unauthenticated local data'
    if lower.startswith('.env') or lower=='secrets.toml' or p.suffix.lower() in {'.pem','.key','.pfx','.p12'}:return 'potential_secret','EXCLUDE_PRIVATE','Local environment/credentials require owner review'
    if top=='assets' or 'historical_thumbnails' in parts:return 'historical_photographs','EXCLUDE_RESTRICTED','Dataset photograph package; redistribution unverified'
    if top=='artifacts':return 'runtime_artifact','SEPARATE_RUNTIME_REVIEW','Original scientific artifacts/weights; see runtime manifest'
    if top=='updates':return 'kaggle_export','SEPARATE_RUNTIME_REVIEW','Kaggle update/export or photograph archive; no automatic redistribution'
    if top in {'research_insights','encoder_audit','demo'}:return top,'REVIEW_DATA','Research/data/example image rights and privacy review required'
    if path.startswith('docs/design_evidence/') or path.startswith('docs/handover/local_audit/'):
        return 'evidence_or_inventory','EXCLUDE_PRIVATE_REVIEW','May contain dataset imagery, uploaded images, paths or analysis snapshots'
    if top=='tests':
        if len(parts)==2 and p.suffix in {'.py','.mjs'}:return 'test_source','INCLUDE','Automated test source; authorized fixtures installed separately'
        return 'test_fixture_or_evidence','REVIEW_DATA','Recorded outputs, reference images or scientific fixtures'
    if path.startswith('docs/screenshots/') or path=='TrendPilot_V4.html':return 'project_design_preview','INCLUDE_PRIVATE_DESIGN','Approved/generated project design; public clearance remains unresolved'
    if top=='frontend':
        if p.suffix.lower() in {'.ttf','.otf'} or 'OFL' in p.name:return 'licensed_fonts','INCLUDE','Bundled OFL fonts and licenses, retain notices'
        if p.suffix.lower() in {'.webp','.png','.jpg'}:return 'project_gui_assets','INCLUDE_PRIVATE_DESIGN','Project-generated reconstruction; public design clearance pending'
        return 'frontend_source','INCLUDE','HTML/CSS/JS and local design provenance'
    if top=='notebooks' and p.suffix=='.ipynb':return 'notebook_pending_review','REVIEW_DATA','Clear outputs/private information before a separate reviewed notebook export'
    if top in PUBLIC_ROOTS and p.suffix in TEXT:return 'source_or_memory','INCLUDE','Project source/config/docs; sanitize local paths in staging'
    if top=='docs':return 'documentation','INCLUDE','Project-authored handover/implementation documentation'
    if len(parts)==1 and (p.suffix in {'.py','.md','.txt','.ps1','.bat','.toml'} or p.name in {'.gitignore','.gitattributes'}):return 'root_source_or_docs','INCLUDE','Project source, dependency lock or team documentation'
    return 'unreviewed_export','REVIEW_DATA','Unknown or recorded research export; do not include by default'

def candidate(path):return classify(path)[1] in {'INCLUDE','INCLUDE_PRIVATE_DESIGN'}

def runtime_entries():
    original=json.loads((ROOT/'docs/design_evidence/phase04/original_artifact_hashes.json').read_text())
    files=set(original)
    files.update(p.relative_to(ROOT).as_posix() for p in (ROOT/'artifacts').rglob('*') if p.is_file())
    files.update(MANDATORY_RESEARCH)
    package=ROOT/SECTION
    manifest=json.loads((package/'SHA256_MANIFEST.json').read_text(encoding='utf-8'))
    files.update(SECTION+'/'+row['file'] for row in manifest);files.add(SECTION+'/SHA256_MANIFEST.json')
    # Existing integration tests refer to these recorded fixtures at module import time.
    for parent in ['tests/phase00','tests/phase01','tests/phase02','tests/phase02_5','tests/phase03','tests/phase04']:
        folder=ROOT/parent
        if folder.exists():files.update(p.relative_to(ROOT).as_posix() for p in folder.rglob('*.json'))
    files.update(['demo/test_product.jpg','docs/design_evidence/phase04/reference_prediction.json','docs/design_evidence/phase05/reference_prediction.json','docs/design_evidence/phase05/archive_verification.json','docs/design_evidence/phase04/original_artifact_hashes.json'])
    rows=[]
    for name in sorted(files):
        path=ROOT/name
        if not path.is_file():continue
        profile='core';purpose='Original trained/configured runtime pipeline';sharing='REVIEW_REQUIRED_NO_AUTOMATIC_REDISTRIBUTION'
        if '/encoder_weights/sentence_bert/' in name:
            purpose='Local Sentence-BERT tokenizer/encoder';sharing='APACHE_2_DECLARED_MODEL_CARD_RETAIN_LICENSE_AND_ATTRIBUTION'
        elif '/encoder_weights/' in name:purpose='CPU EfficientNet-B0 encoder weights; upstream model/training-data review pending'
        elif name.endswith('aligned_image_embeddings.npy'):purpose='Aligned 1280-dimensional historical visual embeddings'
        elif name.endswith('aligned_text_embeddings.npy'):purpose='Aligned 384-dimensional historical text embeddings'
        elif 'classification' in name:purpose='Linear SVM categories/weights and recorded recognition evaluation'
        elif 'pca' in name:purpose='Fitted image/text PCA fusion, unchanged training-time transforms'
        elif 'preprocessor' in name or 'feature' in name:purpose='Original 437/594 feature ordering and regression preprocessing'
        elif 'weekly' in name:purpose='Four original weekly LightGBM models and reconciliation configuration'
        elif 'uncertainty' in name or 'inventory' in name:purpose='Original residual uncertainty or inventory policy/export'
        elif name.endswith('multimodal_catalog.parquet'):purpose='105542 aligned historical catalog metadata rows'
        elif name.endswith('product_demand_profiles.parquet'):purpose='Historical sales/maturity/temporal eligibility profiles'
        if name.startswith(SECTION):
            profile='experimental';purpose='Section 7 package member: ALL manifest-listed members required by verify_manifest, including evidence'
        elif name.startswith('research_insights/'):
            profile='core' if name.endswith('transformed_feature_names.json') else 'research';purpose='Runtime feature schema' if profile=='core' else 'Required Research page evidence'
        elif name.startswith(('tests/','demo/','docs/')):profile='tests';purpose='Existing real-model integration fixture or reference evidence'
        required=profile!='tests'
        if name.endswith('final_inventory_recommendations.csv'):profile='preservation';required=False;purpose='Preserved original export, not read by deployed policy calculator'
        rows.append({'path':name,'bytes':path.stat().st_size,'sha256':sha(path),'purpose':purpose,'profile':profile,
                     'required_for_runtime':required,'sharing_status':sharing,'original_44':name in original})
    return rows

def inventory():
    AUDIT.mkdir(parents=True,exist_ok=True)
    totals=defaultdict(lambda:{'files':0,'bytes':0});largest=[];notebooks=[];count=0
    with (AUDIT/'file_inventory.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=['path','bytes','category','sharing_class','reason']);writer.writeheader()
        for folder,dirs,files in os.walk(ROOT,followlinks=False):
            for name in files:
                path=Path(folder)/name;rel=path.relative_to(ROOT).as_posix()
                try:size=path.stat().st_size
                except OSError:continue
                category,sharing,reason=classify(rel)
                writer.writerow(dict(path=rel,bytes=size,category=category,sharing_class=sharing,reason=reason))
                totals[category]['files']+=1;totals[category]['bytes']+=size;count+=1
                largest.append((size,rel));largest=sorted(largest,reverse=True)[:30]
                if path.suffix=='.ipynb' and not rel.startswith(('.venv/','backups/','distribution/')):notebooks.append(rel)
    runtime=runtime_entries()
    (ROOT/'docs/handover/runtime_manifest.json').write_text(json.dumps({'schema_version':1,'installation_root':'project root','entries':runtime,
       'external_packages':[{'root':'assets/historical_catalog','manifest':'image_manifest.csv',
       'available_images':105100,'catalog_rows':105542,'required_for_core_inference':False,
       'sharing_status':'RESTRICTED_LOCAL_ONLY','verification':'tests/phase05_package.py; requires authorized ZIP and original catalog',
       'archive_sha256':'eb50038b9d359cd2e6369de8ab155557dd99cadf68c2e7820f89635e2080ccb4'}]},indent=2),encoding='utf-8')
    source_conflicts=[];cp=json.loads((ROOT/'.project_memory/checkpoints/phase05_complete.json').read_text())
    for name,digest in cp.get('source_sha256',{}).items():
        if (ROOT/name).is_file() and sha(ROOT/name)!=digest:source_conflicts.append(name)
    result={'files':count,'directory_categories':dict(totals),'largest_files':[{'path':p,'bytes':n} for n,p in largest],
      'notebooks_found':notebooks,'git_repository_exists':(ROOT/'.git').exists(),'phase10_1_evidence_found':False,
      'latest_verified_checkpoint':'Phase 05, 108 tests','source_differences_from_phase05':source_conflicts,
      'runtime_files':len(runtime),'runtime_bytes':sum(r['bytes'] for r in runtime)}
    (AUDIT/'inventory_summary.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in {'directory_categories','largest_files'}},indent=2))

def export(stage):
    stage=Path(stage).resolve()
    if not stage.is_relative_to(ROOT/'distribution'):raise ValueError('Staging must stay under project distribution/')
    stage.mkdir(parents=True,exist_ok=True);files=[];findings=[];encoding_conversions=[]
    # Explicit source candidates, never blindly copy a workspace.
    sources=[]
    for folder in ['src','application','components','views','frontend','scripts','notebooks','.project_memory','.streamlit','.github','tests','docs']:
        sources.extend(p for p in (ROOT/folder).rglob('*') if p.is_file())
    sources+=list(ROOT.glob('*'))
    for source in sources:
        if not source.is_file():continue
        rel=source.relative_to(ROOT).as_posix()
        if not candidate(rel):continue
        if source.stat().st_size>100*1024**2:raise ValueError('Oversized source candidate '+rel)
        target=stage/rel;target.parent.mkdir(parents=True,exist_ok=True)
        if source.suffix in TEXT or source.name.startswith('.git'):
            try:text=source.read_text(encoding='utf-8-sig',errors='strict')
            except UnicodeDecodeError:
                text=source.read_text(encoding='cp1252',errors='strict')
                encoding_conversions.append(rel)
            if SECRET.search(text):findings.append(rel);continue
            # Redact only documentation/checkpoint paths; never rewrite application implementation.
            if source.suffix in {'.md','.json'}:
                text=re.sub(r'[A-Za-z]:[\\/]+Users[\\/]+[^\s"<>]+','<LOCAL_PATH>',text)
                target.write_text(text,encoding='utf-8')
            else:shutil.copy2(source,target)
        else:shutil.copy2(source,target)
        files.append(rel)
    if findings:raise ValueError('Credential-pattern findings require local review: '+', '.join(findings))
    (AUDIT/'source_export.json').write_text(json.dumps({'status':'PREPARED_NOT_PUBLISHED','stage':str(stage),
      'files':files,'candidate_count':len(files),'secret_pattern_findings':findings,'legacy_encodings_detected':encoding_conversions,
      'design_assets_status':'Project-generated assets included for requested private team handover; public design clearance unresolved'},indent=2),encoding='utf-8')
    print(f'Prepared {len(files)} source files; no Git actions performed.')

if __name__=='__main__':
    if '--stage' in sys.argv:export(sys.argv[sys.argv.index('--stage')+1])
    else:inventory()
