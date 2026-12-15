"""Packaging policy and installer behavior; no model fitting or environment mutation."""
import unittest,tempfile,json,zipfile,hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts.handover_audit import candidate,classify
from scripts.install_runtime import install
from scripts.check_runtime import check

class HandoverTests(unittest.TestCase):
    def test_source_policy_excludes_sensitive_restricted_and_generated_material(self):
        for path in ['.venv/Scripts/python.exe','workspace_data/uploads/abc','workspace_data/workspace.sqlite3','backups/a.py',
                     'assets/historical_catalog/catalog_images/010/0108775015.webp','updates/Lebsak_Historical_Thumbnails.zip',
                     'artifacts/aligned_image_embeddings.npy','research_insights/data.csv','docs/design_evidence/phase05/a.png',
                     '.streamlit/secrets.toml','.env','private.key','distribution/Lebsak-3andena/a.py','tests/phase01/reference_prediction.json']:
            self.assertFalse(candidate(path),path)
        for path in ['streamlit_app.py','src/services.py','frontend/js/home.js','frontend/assets/fonts/Caveat-OFL.txt',
                     '.project_memory/SESSION_HANDOFF.md','.github/pull_request_template.md','setup.ps1','tests/test_handover_packaging.py']:
            self.assertTrue(candidate(path),path)
    def fixture(self,root):
        path=Path(root);(path/'docs/handover').mkdir(parents=True)
        payload=b'original-test-runtime';row={'path':'artifacts/model.bin','bytes':len(payload),'sha256':hashlib.sha256(payload).hexdigest(),'profile':'core'}
        manifest=path/'docs/handover/runtime_manifest.json';manifest.write_text(json.dumps({'entries':[row]}))
        package=path/'package.zip'
        with zipfile.ZipFile(package,'w') as archive:archive.writestr(row['path'],payload)
        return path,package,manifest,payload
    def test_install_hashes_and_matching_existing_files(self):
        with tempfile.TemporaryDirectory() as root:
            path,package,manifest,payload=self.fixture(root)
            with self.assertRaises(ValueError):install(path,package)
            self.assertEqual(install(path,package,True)['installed'],1)
            self.assertEqual(install(path,package,True)['installed'],0)
            self.assertEqual(check(path,manifest,{'core'},True)['status'],'PASS')
    def test_refuses_different_existing_artifact_without_overwrite(self):
        with tempfile.TemporaryDirectory() as root:
            path,package,manifest,payload=self.fixture(root)
            (path/'artifacts').mkdir();file=path/'artifacts/model.bin';file.write_bytes(b'keep-this')
            with self.assertRaises(ValueError):install(path,package,True)
            self.assertEqual(file.read_bytes(),b'keep-this')
    def test_refuses_traversal_and_bad_hash_before_writes(self):
        for name,payload in [('../escape',b'bad'),('artifacts/model.bin',b'x'*21)]:
            with tempfile.TemporaryDirectory() as root:
                path,package,manifest,_=self.fixture(root)
                with zipfile.ZipFile(package,'w') as archive:archive.writestr(name,payload)
                with self.assertRaises(ValueError):install(path,package,True)
                self.assertFalse((path/'artifacts/model.bin').exists())
    def test_missing_runtime_is_explicit(self):
        with tempfile.TemporaryDirectory() as root:
            path,package,manifest,_=self.fixture(root)
            result=check(path,manifest,{'core'},True)
            self.assertEqual(result['status'],'INCOMPLETE');self.assertEqual(result['missing'],['artifacts/model.bin'])

if __name__=='__main__':unittest.main()
