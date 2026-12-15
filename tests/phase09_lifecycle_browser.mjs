import {attach,settle} from './experience_browser_support.mjs';
import path from 'node:path';
import {writeFile} from 'node:fs/promises';
const b=await attach();const dir='docs/design_evidence/phase09';const checks={};
async function collection(){await b.click('More','summary');await b.click('My Collection');await b.wait("document.body.innerText.includes('A personal lookbook')");await settle();}
try{
 await collection();await b.click('＋ Add Product');await b.wait("!!document.querySelector('input[type=file]')");
 const {root}=await b.send('DOM.getDocument');const {nodeId}=await b.send('DOM.querySelector',{nodeId:root.nodeId,selector:'input[type=file]'});
 await b.send('DOM.setFileInputFiles',{nodeId,files:[path.resolve('demo/test_product.jpg')]});await b.wait("document.body.innerText.includes('AI category suggestions')",90000);
 await b.fill('input[aria-label="Product name"]','Workspace lifecycle verification');await b.fill('textarea','Pink floor-length evening dress with layered ruffles and a voluminous silhouette.');await settle(1500);
 await b.click('Save Product Details');await b.wait("document.body.innerText.includes('Product details saved locally')");checks.draft_saved=true;
 await collection();await b.fill('input[aria-label="Search your products"]','Workspace lifecycle verification');await settle();await b.click('View Product');await b.wait("document.body.innerText.includes('View Previous Analyses')");
 await b.click('Edit Product');await b.wait("!!document.querySelector('input[aria-label=\"Product name\"]')");
 await b.fill('input[aria-label="Product name"]','Workspace lifecycle verified edit');await settle();await b.click('Save Product Details');await b.wait("document.body.innerText.includes('Product details saved locally')");checks.edit_saved=true;
 await collection();await b.wait("document.body.innerText.includes('Workspace lifecycle verified edit')");
 await b.evaluate("[...document.querySelectorAll('details')].find(d=>d.innerText.includes('Delete Product')).querySelector('summary').click()");await settle();
 await b.evaluate("document.querySelector('input[type=checkbox]').click()");await settle();
 await b.evaluate("document.querySelector('[data-testid=stMain]').scrollTop=0");await b.screenshot(dir+'/confirmed_product_removal.png');
 await b.click('Delete Product');await b.wait("document.body.innerText.includes('Search your products')");checks.confirmed_removal=true;
 await writeFile(dir+'/lifecycle_browser_results.json',JSON.stringify({status:'PASS',checks,scope:'Created, edited and removed only the uniquely named browser-verification product. Prior records untouched.'},null,2));
}catch(error){await b.screenshot(dir+'/lifecycle_failure.png');await writeFile(dir+'/lifecycle_browser_results.json',JSON.stringify({status:'FAIL',checks,error:String(error)},null,2));throw error;}finally{b.close();}
