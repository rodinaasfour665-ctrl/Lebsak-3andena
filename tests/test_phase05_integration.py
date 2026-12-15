"""Independent package, standalone retrieval and saved evidence integration checks."""
import unittest,json,hashlib,tempfile,sys,subprocess,zipfile,time
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
from datetime import date
from copy import deepcopy
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src import catalog,services,similarity
from src.historical_images import image_manifest,resolve_thumbnail,available_article_ids
from application.similarity_state import SearchState
from application.similarity_workflow import run_search
OUT=ROOT/'docs/design_evidence/phase05'

class PackageTests(unittest.TestCase):
    def test_archive_digest_and_original_report(self):
        with (ROOT/'updates/Lebsak_Historical_Thumbnails.zip').open('rb') as stream:
            self.assertEqual(hashlib.file_digest(stream,'sha256').hexdigest(),'eb50038b9d359cd2e6369de8ab155557dd99cadf68c2e7820f89635e2080ccb4')
        result=json.loads((OUT/'archive_verification.json').read_text())
        self.assertEqual(result['crc_verified_entries'],105105)
        self.assertEqual(result['verified_thumbnails'],105100)
        self.assertFalse(json.loads((ROOT/'assets/historical_catalog/IMAGE_EXPORT_REPORT.json').read_text())['archive_verified'])
    def test_every_thumbnail_resolves_and_matches_its_hash(self):
        manifest=image_manifest();self.assertEqual(len(manifest),105542)
        self.assertEqual(set(manifest),set(catalog._catalog().article_id))
        verified=0;missing=0;started=time.perf_counter()
        for aid,row in manifest.items():
            self.assertEqual(len(aid),10);path=resolve_thumbnail(aid)
            if row.available:
                self.assertIsNotNone(path,aid);self.assertEqual(path.stem,aid)
                data=path.read_bytes();self.assertEqual(len(data),row.size)
                self.assertEqual(hashlib.sha256(data).hexdigest(),row.sha256,aid);verified+=1
            else:self.assertIsNone(path);missing+=1
        self.assertEqual((verified,missing),(105100,442))
        (OUT/'all_thumbnail_test.json').write_text(json.dumps({'status':'PASS','verified':verified,'missing':missing,'seconds':time.perf_counter()-started},indent=2))
    def test_safe_archive_members_and_duplicate_destinations(self):
        from phase05_package import safe_members
        for names in [['../bad'],['/absolute'],['C:/bad'],['a\\b'],['CON.webp'],['A.webp','a.webp'],['file','file/child.webp']]:
            with self.subTest(names=names),self.assertRaises(ValueError):safe_members([zipfile.ZipInfo(n) for n in names])
        link=zipfile.ZipInfo('symlink');link.external_attr=0o120777<<16
        with self.assertRaises(ValueError):safe_members([link])
    def test_exact_ids_missing_and_available_only(self):
        self.assertIsNone(resolve_thumbnail(108775015));self.assertIsNone(resolve_thumbnail('0174057028'))
        self.assertEqual(resolve_thumbnail('0108775015').stem,'0108775015')
        self.assertEqual(catalog.browse(images_only=True)['total'],105100)
        frame=catalog._catalog()
        self.assertEqual(available_article_ids(),frozenset(frame.loc[frame.has_image,'article_id']))
        row=catalog.detail('0108775015');self.assertEqual(row['image_path'].stem,row['article_id'])

class RetrievalTests(unittest.TestCase):
    def test_real_historical_modes_self_exclusion_and_original_scoring(self):
        from src.temporal_features import retrieve_batch
        from src.retrieval_resources import get_aligned_embeddings
        query=similarity.historical_query('0108775015');arrays=get_aligned_embeddings();frame=similarity._population()
        original=retrieve_batch(query['image_vector'][None,:],query['text_vector'][None,:],arrays.image_embeddings,arrays.text_embeddings,
            [True],[True],frame.has_image,frame.has_text,k=13)
        for method in ['image','text','multimodal']:
            result=similarity.search(method=method,image_vector=query['image_vector'],text_vector=query['text_vector'],exclude_article_id='0108775015',k=12)
            ids,scores=original[method][0];expected=[(frame.iloc[int(i)].article_id,float(s)) for i,s in zip(ids,scores) if frame.iloc[int(i)].article_id!='0108775015'][:12]
            if method!='text':self.assertEqual([r['article_id'] for r in result['records']],[aid for aid,_ in expected])
            else:
                # Original argpartition arbitrarily orders/selects exactly tied text embeddings.
                # New standalone ties are deterministic; saved forecast ordering is never changed.
                cutoff=expected[-1][1]
                strict={aid for aid,score in expected if score>cutoff+1e-6}
                self.assertTrue(strict.issubset({r['article_id'] for r in result['records']}))
                for row in result['records']:
                    index=int(row['embedding_index'])
                    self.assertAlmostEqual(row['similarity'],float(arrays.text_embeddings[index]@query['text_vector']),places=6)
            np.testing.assert_allclose([r['similarity'] for r in result['records']],[score for _,score in expected],atol=1e-6)
    def test_modality_availability_and_empty_query(self):
        missing=similarity.historical_query('0174057028');self.assertIsNone(missing['image_vector'])
        with self.assertRaises(ValueError):similarity.search(method='image',image_vector=missing['image_vector'])
        with self.assertRaises(ValueError):similarity.semantic_text(' ')
        with self.assertRaises(ValueError):similarity.historical_query('174057028')
        result=similarity.search(method='text',text_vector=missing['text_vector'],exclude_article_id='0174057028',k=3)
        self.assertEqual(len(result['records']),3)
    def test_private_query_embedding_reuse_and_filters(self):
        from src import encoder_adapter
        a=SearchState();a.set_image((ROOT/'demo/test_product.jpg').read_bytes());a.set_text('pink ruffled evening dress')
        with patch.object(encoder_adapter,'encode_image',wraps=encoder_adapter.encode_image) as encode:
            image=run_search(a,'image','uploaded');self.assertEqual(encode.call_count,1)
            run_search(a,'multimodal','uploaded');self.assertEqual(encode.call_count,1)
            text=a.text_vector
            run_search(a,'text','uploaded',category='Dress',color='Pink',images_only=True)
            self.assertIs(a.text_vector,text)
        self.assertTrue(all(row['product_type_name']=='Dress' and row['colour_group_name']=='Pink' for row in a.results['records']))
        self.assertTrue(all(row['article_id'] in available_article_ids() for row in a.results['records']))
        b=SearchState();self.assertIsNone(b.results);self.assertIsNone(b.features)
        old=a.completed_fingerprint;a.set_text('charcoal jacket');self.assertNotEqual(old,a.fingerprint('text','uploaded','Dress','Pink',True))
        a.set_image(None);self.assertIsNone(a.features)
        with self.assertRaises(ValueError):run_search(b,'image','historical:',historical_id='')
    def test_fresh_image_only_and_text_only_never_load_forecasters(self):
        probes=[("from pathlib import Path; from src.services import image_features; from src.similarity import search; f=image_features(Path('demo/test_product.jpg').read_bytes()); search(method='image',image_vector=f.vector,k=3)","load_text_encoder"),
                ("from src.similarity import search,semantic_text; search(method='text',text_vector=semantic_text('pink ruffle dress'),k=3)","load_image_encoder")]
        for code,unused in probes:
            tail=f"; from src.resources import get_forecast_resources; from src.encoder_adapter import {unused}; assert get_forecast_resources.cache_info().misses==0; assert {unused}.cache_info().misses==0; print('isolated_ok')"
            probe=subprocess.run([sys.executable,'-c',code+tail],cwd=ROOT,capture_output=True,text=True,timeout=60,check=True)
            self.assertIn('isolated_ok',probe.stdout)
    def test_shared_mmaps_and_no_catalog_model_loading(self):
        from src.retrieval_resources import get_aligned_embeddings
        from src.resources import get_forecast_resources
        a=get_aligned_embeddings();b=get_forecast_resources()
        self.assertIs(a.image_embeddings,b.image_embeddings);self.assertIs(a.text_embeddings,b.text_embeddings)
        self.assertIsInstance(a.image_embeddings,np.memmap)
        code="import sys; from src.catalog import browse; r=browse(images_only=True); assert r['total']==105100; assert 'torch' not in sys.modules; assert 'transformers' not in sys.modules; print('catalog_light_ok')"
        probe=subprocess.run([sys.executable,'-c',code],cwd=ROOT,capture_output=True,text=True,check=True,timeout=60)
        self.assertIn('catalog_light_ok',probe.stdout)

class EvidenceTests(unittest.TestCase):
    def test_actual_products_a_b_and_reopened_evidence_are_isolated(self):
        from application.state import Analysis,Workspace
        from application.persistence import save_product,save_analysis,reopen_analysis
        from src.workspace_store import WorkspaceStore
        from streamlit.testing.v1 import AppTest
        image=(ROOT/'demo/test_product.jpg').read_bytes();features=services.image_features(image)
        inputs=[('Pink Layered Ruffle Gown','Pink floor-length evening dress with layered ruffles and a voluminous silhouette.'),
                ('Pink Evening Gown','A pink floor-length evening dress with cascading ruffles.')]
        completed=[]
        with tempfile.TemporaryDirectory() as folder,patch.dict('os.environ',{'LEBSAK_WORKSPACE_DIR':folder}):
            for name,description in inputs:
                a=Analysis();a.set_image(image);a.update(product_name=name,product_type='Dress',description=description,launch_date=date(2026,12,13),category_confirmed=True)
                a.forecast_result=services.predict_validated_product(image,name,'Dress',description,date(2026,12,13),category_confirmed=True,features=features)
                self.assertEqual(a.forecast_result['status'],'SUCCESS')
                a.completed_analysis_id=a.analysis_id;a.completed_job_id=a.analysis_id;a.completed_fingerprint=a.fingerprint();a.analysis_status='SUCCESS'
                save_product(a);save_analysis(a);completed.append(a)
            self.assertNotEqual(completed[0].forecast_result['forecast']['similar_products']['text'],completed[1].forecast_result['forecast']['similar_products']['text'])
            app=AppTest.from_file(str(ROOT/'streamlit_app.py')).run(timeout=30)
            before=json.dumps([a.forecast_result['forecast']['similar_products'] for a in completed],sort_keys=True)
            with patch.object(services,'predict_validated_product',side_effect=AssertionError('Forecast repeated')),patch.object(services,'search_similar_products',side_effect=AssertionError('Evidence replaced')):
                for a in [completed[0],completed[1],reopen_analysis(WorkspaceStore().analyses()[-1])]:
                    app.session_state['tp_workspace']=Workspace(current=a)
                    app.session_state['tp_similarity_context']='evidence'
                    app.switch_page('views/explorer.py').run(timeout=30)
                    self.assertEqual(list(app.exception),[])
                    self.assertTrue(any(a.analysis_id in caption.value for caption in app.caption))
            self.assertEqual(before,json.dumps([a.forecast_result['forecast']['similar_products'] for a in completed],sort_keys=True))
            (OUT/'product_a_b_evidence.json').write_text(json.dumps({'status':'PASS','analysis_ids':[a.analysis_id for a in completed],'text_neighbors_differ':True,'saved_order_scores_preserved':True,'reopened_without_forecasting':True},indent=2))

if __name__=='__main__':unittest.main()
