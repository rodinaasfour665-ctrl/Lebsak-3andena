import io,json,tempfile,unittest
from pathlib import Path
from hashlib import sha256
from unittest.mock import patch
from PIL import Image
from src import catalog,services
from src.visual_descriptors import describe
from src.workspace_store import WorkspaceStore
from application.state import Analysis,Workspace
from application.workflow import recognize,prepare_job,execute_pending

ROOT=Path(__file__).resolve().parents[1]
def png(color,size=(64,64)):
    out=io.BytesIO();Image.new('RGB',size,color).save(out,format='PNG');return out.getvalue()

class CatalogTests(unittest.TestCase):
    def test_real_identity_and_pagination(self):
        with patch.object(services,'predict_validated_product',side_effect=AssertionError('Catalog forecast')):
            first=catalog.browse();second=catalog.browse(page=2)
        self.assertEqual(first['total'],105542)
        self.assertEqual(len(first['records']),12)
        self.assertFalse({r['article_id'] for r in first['records']} & {r['article_id'] for r in second['records']})
        row=first['records'][0];detail=catalog.detail(row['article_id'])
        self.assertEqual(detail['prod_name'],row['prod_name']);self.assertEqual(detail['image_path'].stem,row['article_id'])
    def test_search_filters_sort(self):
        item=catalog.browse()['records'][0]
        result=catalog.browse(item['prod_name'],item['product_type_name'],item['colour_group_name'],'Name')
        self.assertGreater(result['total'],0)
        self.assertTrue(all(r['colour_group_name']==item['colour_group_name'] for r in result['records']))
        self.assertEqual(catalog.browse('xyzzzz_no_product')['total'],0)
        self.assertEqual(catalog.browse(page=999999)['page'],catalog.browse()['pages'])

class DescriptorTests(unittest.TestCase):
    def test_solid_palette_and_texture(self):
        result=describe(png('red'));self.assertEqual(result['palette'],[{'hex':'#FF0000','proportion':1.0}])
        self.assertEqual(result['texture']['glcm_contrast'],0)
        self.assertEqual(result['texture']['glcm_homogeneity'],1)
        self.assertEqual(result['texture']['edge_density'],0)
        self.assertIsNone(result['pattern']['maximum_offset_correlation'])
    def test_reproducibility_and_pattern(self):
        image=Image.new('RGB',(64,64));image.putdata([(255,255,255) if (x//4)%2 else (0,0,0) for y in range(64) for x in range(64)])
        out=io.BytesIO();image.save(out,format='PNG');a=describe(out.getvalue());b=describe(out.getvalue())
        self.assertEqual(a,b);self.assertAlmostEqual(sum(p['proportion'] for p in a['palette']),1)
        self.assertGreater(a['pattern']['maximum_offset_correlation'],.99)
        self.assertGreater(a['texture']['edge_density'],0)
    def test_invalid_image(self):
        with self.assertRaises(ValueError):describe(b'not an image')

class StorageTests(unittest.TestCase):
    def test_reopen_persistent_analysis_and_scenarios(self):
        from application.persistence import save_product,save_analysis,reopen_analysis
        from datetime import date
        with tempfile.TemporaryDirectory() as root,patch.dict('os.environ',{'LEBSAK_WORKSPACE_DIR':root}):
            a=Analysis();a.set_image(png('red'),'red.png')
            a.update(product_name='Original',product_type='Dress',description='Red dress',launch_date=date(2026,12,13),category_confirmed=True)
            a.forecast_result={'status':'SUCCESS','forecast':{'expected_demand':1},'confirmed_product_type':'Dress'}
            a.completed_job_id='saved-job';a.completed_analysis_id=a.analysis_id
            a.completed_fingerprint=a.fingerprint();a.analysis_status='SUCCESS'
            save_product(a);save_analysis(a)
            store=WorkspaceStore(root);store.save_scenario('saved-job',{'order_quantity':3})
            a.update(product_name='Edited')
            restored=reopen_analysis(WorkspaceStore(root).analyses()[0])
            self.assertTrue(restored.has_current_result());self.assertEqual(restored.product_name,'Original')
            self.assertEqual(store.scenarios('saved-job')[0]['snapshot']['order_quantity'],3)
    def test_restart_edit_and_immutable_snapshots(self):
        with tempfile.TemporaryDirectory() as root:
            store=WorkspaceStore(root);pid=store.save_product(png('red'),{'product_name':'Original'})
            store.save_analysis('one',pid,{'name':'Original'})
            store.save_product(png('blue'),{'product_name':'Edited'},pid)
            store.save_analysis('one',pid,{'name':'Overwrite forbidden'})
            reopened=WorkspaceStore(root)
            self.assertEqual(reopened.products()[0]['id'],pid)
            self.assertEqual(reopened.products()[0]['metadata']['product_name'],'Edited')
            self.assertEqual(reopened.analyses()[0]['snapshot']['name'],'Original')
            self.assertEqual(reopened.image(reopened.products()[0]['image_hash']),png('blue'))
            with self.assertRaises(ValueError):store.image('../bad')

class ReuseTests(unittest.TestCase):
    def test_real_embedding_reuse_and_invalidation(self):
        from src import encoder_adapter
        a=Analysis();a.set_image((ROOT/'demo/test_product.jpg').read_bytes())
        with patch.object(encoder_adapter,'encode_image',wraps=encoder_adapter.encode_image) as encode:
            recognize(a);recognize(a);self.assertEqual(encode.call_count,1)
            a.update(product_name='Edited name');recognize(a);self.assertEqual(encode.call_count,1)
            from datetime import date
            a.update(product_name='Pink Layered Ruffle Gown',product_type='dReSs',description='Pink floor-length evening dress with layered ruffles and a voluminous silhouette.',launch_date=date(2026,12,13))
            a.update(category_confirmed=True)
            w=Workspace(current=a)
            self.assertEqual(prepare_job(w),'VALIDATED')
            self.assertEqual(execute_pending(w),'SUCCESS')
            self.assertEqual(encode.call_count,1)
            self.assertEqual(a.forecast_result['forecast']['expected_demand'],5.685413180477759)
        self.assertEqual(a.recognition_result['suggested_type'],'Dress')
        features=a.image_features
        with self.assertRaises(ValueError):services.recognize_product(png('red'),features=features)
        a.set_image(png('blue'));self.assertIsNone(a.image_features);self.assertIsNone(a.visual_result)
        self.assertFalse(a.category_confirmed)
    def test_original_hashes(self):
        hashes=json.loads((ROOT/'docs/design_evidence/phase04/original_artifact_hashes.json').read_text())
        self.assertEqual(len(hashes),44)
        for name,digest in hashes.items():self.assertEqual(sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)

if __name__=='__main__':unittest.main()
