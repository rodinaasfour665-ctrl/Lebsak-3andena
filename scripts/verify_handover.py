"""Concrete local readiness checks; never commits, pushes or deserializes runtime assets."""
from pathlib import Path
import json,subprocess,sys,hashlib,zipfile,tempfile,shutil,os
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts.handover_audit import candidate,SECRET
from scripts.install_runtime import install

def run():
    stage=ROOT/'distribution/Lebsak-3andena';out=ROOT/'docs/handover/local_audit'
    def git(*args,input=None):return subprocess.run(['git','-C',str(stage),*args],input=input,text=True,capture_output=True,check=True).stdout
    paths=git('ls-files','--others','--exclude-standard').splitlines()
    violations=[p for p in paths if not candidate(p) or (stage/p).stat().st_size>100*1024**2]
    assert not violations,violations
    assert not git('ls-files').strip(),'No files should have been staged/tracked by this task'
    assert not git('remote').strip(),'No remote should be configured'
    protected=['.venv/x','backups/x','workspace_data/uploads/a.png','assets/historical_catalog/catalog_images/a.webp',
               'updates/Lebsak_Historical_Thumbnails.zip','artifacts/model.pkl','research_insights/data.csv',
               '.env','.streamlit/secrets.toml','private.key','docs/design_evidence/phase05/a.png','tests/phase01/reference_prediction.json']
    probe=subprocess.run(['git','-C',str(stage),'check-ignore','--stdin','-z'],input=('\0'.join(protected)+'\0').encode(),capture_output=True,check=True)
    ignored=set(probe.stdout.decode().strip('\0').split('\0'))
    assert ignored==set(protected),(set(protected)-ignored)
    secrets=[];python_count=0;identical=True
    for name in paths:
        file=stage/name
        if file.suffix in {'.py','.md','.json','.html','.css','.js','.mjs','.toml','.txt','.ps1','.bat'}:
            try:text=file.read_text(encoding='utf-8-sig')
            except UnicodeDecodeError:text=file.read_text(encoding='cp1252')
            if SECRET.search(text):secrets.append(name)
        if file.suffix=='.py':
            compile(file.read_bytes(),name,'exec');python_count+=1
            identical &= file.read_bytes()==(ROOT/name).read_bytes()
    assert not secrets,secrets
    assert identical,'Source staging must preserve Python bytes'
    # Fresh process: imports must resolve inside staging, not the original checkout.
    code="from pathlib import Path; from streamlit.testing.v1 import AppTest; app=AppTest.from_file('streamlit_app.py').run(timeout=30); assert len(app.exception)==0,[e.message for e in app.exception]; import application.state,components.navigation; assert Path(application.state.__file__).resolve().is_relative_to(Path.cwd()); assert Path(components.navigation.__file__).resolve().is_relative_to(Path.cwd()); from components.navigation import ROUTES; assert len(ROUTES)==12; print('staged_home_passed')"
    smoke=subprocess.run([sys.executable,'-c',code],cwd=stage,capture_output=True,text=True,timeout=60)
    (out/'staged_home_smoke.log').write_text(smoke.stdout+'\n'+smoke.stderr,encoding='utf-8')
    assert smoke.returncode==0,smoke.stderr[-1500:]
    licensed=ROOT/'distribution/Lebsak-SentenceBERT-Apache2-runtime.zip'
    with tempfile.TemporaryDirectory(prefix='lebsak-runtime-check-') as folder:
        target=Path(folder);(target/'docs/handover/licenses').mkdir(parents=True)
        shutil.copy2(ROOT/'docs/handover/runtime_manifest.json',target/'docs/handover/runtime_manifest.json')
        shutil.copy2(ROOT/'docs/handover/licenses/Apache-2.0.txt',target/'docs/handover/licenses/Apache-2.0.txt')
        installed=install(target,licensed,True)
        repeated=install(target,licensed,True)
        assert installed['installed']>0 and repeated['installed']==0
    original=json.loads((ROOT/'docs/design_evidence/phase04/original_artifact_hashes.json').read_text())
    for name,digest in original.items():
        with (ROOT/name).open('rb') as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==digest,name
    cp=json.loads((ROOT/'.project_memory/checkpoints/phase05_complete.json').read_text())
    changed=[name for name,digest in cp['source_sha256'].items() if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest]
    # Application code and trained artifacts remain untouched by packaging.
    assert not [name for name in changed if name.startswith(('src/','application/','components/','views/'))],changed
    archive=ROOT/'distribution/Lebsak-3andena-source.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as package:
        for name in paths:package.write(stage/name,'Lebsak-3andena/'+name)
    result={'status':'PASS','source_files':len(paths),'python_files_compiled':python_count,'python_bytes_preserved':identical,
       'maximum_source_file_bytes':max((stage/p).stat().st_size for p in paths),
       'secret_pattern_findings':secrets,'restricted_or_oversize_git_candidates':violations,'ignore_contracts_checked':len(protected),
       'staged_home_apptest':True,'all_twelve_pages_registered':True,'clean_source_has_runtime_assets':False,
       'licensed_runtime_install':installed,'repeat_install_preserved_files':repeated,
       'original_44_hashes_preserved':len(original),'application_source_unchanged':True,
       'tracked_files':0,'commits_created':0,'remotes_configured':0,'published':False,
       'source_archive_bytes':archive.stat().st_size,'source_archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),
       'new_machine_network_install_verified':False,'phase10_1_verified':False}
    (out/'readiness_checks.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))

if __name__=='__main__':run()
