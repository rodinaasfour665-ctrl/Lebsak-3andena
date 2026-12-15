import {Browser} from './browser_cdp.mjs';
import {writeFile} from 'node:fs/promises';
import path from 'node:path';
const b=await Browser.open('http://127.0.0.1:8545/discover');
const dir='docs/design_evidence/phase05';const checks={};
const settle=async(ms=1000)=>new Promise(r=>setTimeout(r,ms));
async function capture(name){
 await b.evaluate("document.querySelector('[data-testid=stMain]').scrollTop=0");await settle();
 await b.screenshot(dir+'/'+name+'_desktop.png');
 await b.send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await settle();
 await b.evaluate("document.querySelector('[data-testid=stMain]').scrollTop=0");await settle();await b.screenshot(dir+'/'+name+'_mobile.png');
 const gallery=await b.evaluate("!!document.querySelector('.st-key-similarity-gallery,.st-key-catalog-gallery')");
 if(gallery){await b.evaluate("document.querySelector('.st-key-similarity-gallery,.st-key-catalog-gallery').scrollIntoView()");await settle();await b.screenshot(dir+'/'+name+'_gallery_mobile.png');}
 checks[name+'_mobile_no_overflow']=await b.evaluate('document.documentElement.scrollWidth<=innerWidth');
 await b.send('Emulation.setDeviceMetricsOverride',{width:1440,height:1100,deviceScaleFactor:1,mobile:false});await settle();
 await b.evaluate("document.querySelector('[data-testid=stMain]').scrollTop=0");await settle();
}
async function choose(label,value){
 const expression=`(()=>{const el=[...document.querySelectorAll('[data-testid=stSelectbox]')].find(e=>e.innerText.includes(${JSON.stringify(label)}));el.scrollIntoView({block:'center'});const r=el.querySelector('[role=combobox]').getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2};})()`;
 const point=await b.evaluate(expression);
 const click=async()=>{await b.send('Input.dispatchMouseEvent',{type:'mousePressed',...point,button:'left',clickCount:1});await b.send('Input.dispatchMouseEvent',{type:'mouseReleased',...point,button:'left',clickCount:1});};
 await click();
 try{await b.wait("document.querySelectorAll('[role=option]').length>0",8000);}catch{await click();await b.wait("document.querySelectorAll('[role=option]').length>0",8000);}
 await b.evaluate(`[...document.querySelectorAll('[role=option]')].find(e=>e.textContent.trim()===${JSON.stringify(value)}).click()`);await settle(1500);
}
async function mode(value){await b.evaluate(`[...document.querySelectorAll('label')].find(e=>e.innerText.trim()===${JSON.stringify(value)}).querySelector('input').click()`);await settle(1500);}
async function searched(){await b.click('Find Similar Products');await b.wait("document.body.innerText.includes('eligible catalog candidates')",90000);await settle(1500);}
try{
 await b.wait("document.querySelectorAll('.st-key-catalog-gallery img.historical-article-image').length===12");await settle(1500);
 checks.catalog=true;checks.lazy_images=await b.evaluate("[...document.querySelectorAll('img.historical-article-image')].every(i=>i.loading==='lazy')");
 await capture('discover');await b.click('View product');await b.wait("document.body.innerText.includes('Historical weekly sales')");await settle(1500);await capture('product_details');checks.details=true;
 await b.click('Find Similar Products');await b.wait("document.body.innerText.includes('Historical article ID')");await settle();
 await searched();checks.historical_self_excluded=await b.evaluate("[...document.querySelectorAll('.st-key-similarity-gallery img')].every(i=>!i.alt.endsWith('0108775015'))");
 await capture('historical_visual_similarity');
 await choose('Query source','Upload photograph');await mode('Text Similarity');
 await b.fill('textarea','pink floor-length evening dress with layered ruffles');await settle(1500);await searched();await capture('text_similarity');checks.free_text_without_image=true;
 await mode('Visual Similarity');
 const {root}=await b.send('DOM.getDocument');const {nodeId}=await b.send('DOM.querySelector',{nodeId:root.nodeId,selector:'input[type=file]'});
 await b.send('DOM.setFileInputFiles',{nodeId,files:[path.resolve('demo/test_product.jpg')]});await settle(2000);
 await searched();await capture('visual_similarity');checks.image_upload=true;
 await mode('Multimodal Similarity');await searched();await capture('multimodal_similarity');checks.multimodal=true;
 // Reopen actual persisted evidence, never substitute the standalone matches.
 await b.click('More','summary');await b.click('My Analyses');await b.wait("document.body.innerText.includes('Open analysis')");await settle();
 await b.click('Open analysis');await b.wait("document.body.innerText.includes('Expected four-week demand')");await settle();
 await b.click('View Similar Products');await b.wait("document.body.innerText.includes('Recorded, not recomputed')");await settle(1500);await capture('forecast_linked_similarity');checks.forecast_context=true;
 await b.click('Back to Forecast Results');await b.wait("document.body.innerText.includes('Expected four-week demand')");await b.click('View Product Insights');
 await b.wait("document.body.innerText.includes('Similarity intelligence')");await settle(1500);
 await capture('product_insights');
 await b.evaluate("[...document.querySelectorAll('h3')].find(e=>e.textContent.includes('Similarity intelligence'))?.scrollIntoView()");await settle();await b.screenshot(dir+'/product_insights_photographs_desktop.png');checks.insights_photos=await b.evaluate("document.querySelectorAll('img.historical-article-image').length>0");
 await b.send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await settle();await b.evaluate("[...document.querySelectorAll('h3')].find(e=>e.textContent.includes('Similarity intelligence'))?.scrollIntoView()");await settle();await b.screenshot(dir+'/product_insights_photographs_mobile.png');await b.send('Emulation.setDeviceMetricsOverride',{width:1440,height:1100,deviceScaleFactor:1,mobile:false});await settle();
 await b.click('More','summary');await b.click('My Analyses');await b.wait("document.body.innerText.includes('Open analysis')");await settle();await b.click('Open analysis');await b.wait("document.body.innerText.includes('Expected four-week demand')");await b.click('View Similar Products');await b.wait("document.body.innerText.includes('Recorded, not recomputed')");await settle(1500);await capture('reopened_analysis_evidence');checks.reopened=true;
 await writeFile(dir+'/browser_results.json',JSON.stringify({status:'PASS',checks},null,2));
}catch(error){await b.screenshot(dir+'/browser_failure.png');await writeFile(dir+'/browser_results.json',JSON.stringify({status:'FAIL',checks,error:String(error)},null,2));throw error;}finally{b.close();}
