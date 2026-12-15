import {Browser} from './browser_cdp.mjs';
import path from 'node:path';
import {writeFile} from 'node:fs/promises';
const b=await Browser.open('http://127.0.0.1:8546/studio');
const dir='docs/design_evidence/phase06';const checks={};
try{
 await b.wait("!!document.querySelector('input[type=file]')");
 const {root}=await b.send('DOM.getDocument');const {nodeId}=await b.send('DOM.querySelector',{nodeId:root.nodeId,selector:'input[type=file]'});
 await b.send('DOM.setFileInputFiles',{nodeId,files:[path.resolve('demo/test_product.jpg')]});
 await b.wait("document.body.innerText.includes('AI category suggestions')",90000);
 await b.fill('input[aria-label="Product name"]','Pink Layered Ruffle Gown');
 await b.fill('input[aria-label="Product category"]','Dress');
 await b.fill('textarea','Pink floor-length evening dress with layered ruffles and a voluminous silhouette.');
 await new Promise(r=>setTimeout(r,1500));
 await b.send('Input.dispatchKeyEvent',{type:'keyDown',key:'Escape',code:'Escape',windowsVirtualKeyCode:27});
 await b.evaluate("document.querySelector('input[type=checkbox]').click()");await b.wait("document.querySelector('input[type=checkbox]')?.checked");
 await new Promise(r=>setTimeout(r,1500));
 if(!await b.evaluate("document.querySelector('input[type=checkbox]')?.checked")){
  await b.evaluate("document.querySelector('input[type=checkbox]').click()");await new Promise(r=>setTimeout(r,1500));
 }
 await b.click('Continue to Visual Analysis');
 await b.wait("document.body.innerText.includes('Continue to Full Analysis')",90000);
 await b.click('Continue to Full Analysis');
 try{await b.wait("document.body.innerText.includes('Product Intelligence Studio')",10000);await b.screenshot(dir+'/processing_desktop.png');checks.processing_visible=true;}catch{checks.processing_visible=false;}
 await b.wait("document.body.innerText.includes('Expected four-week demand')",90000);
 await b.wait("document.querySelectorAll('.js-plotly-plot').length>0");await new Promise(r=>setTimeout(r,1500));
 await b.screenshot(dir+'/forecast_desktop.png');checks.forecast=true;
 await b.evaluate("[...document.querySelectorAll('label')].find(e=>e.innerText==='Cumulative').click()");
 await new Promise(r=>setTimeout(r,1000));await b.screenshot(dir+'/forecast_cumulative.png');checks.cumulative=true;
 await b.send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await new Promise(r=>setTimeout(r,700));
 await b.screenshot(dir+'/forecast_mobile.png');checks.mobile_no_overflow=await b.evaluate('document.documentElement.scrollWidth<=innerWidth');
 await writeFile(dir+'/browser_results.json',JSON.stringify({status:'PASS',checks},null,2));
}catch(error){await b.screenshot(dir+'/failure.png');await writeFile(dir+'/browser_results.json',JSON.stringify({status:'FAIL',checks,error:String(error)},null,2));throw error;}finally{b.close();}
