import {attach,settle} from './experience_browser_support.mjs';
import {writeFile} from 'node:fs/promises';
const b=await attach();const dir='docs/design_evidence/phase09';const checks={};
try{
 await settle();await b.click('More','summary');await b.click('My Collection');await b.wait("document.body.innerText.includes('A personal lookbook')");await settle(1500);
 await b.evaluate("document.querySelector('[data-testid=stMain]').scrollTop=0");await b.screenshot(dir+'/collection_desktop.png');checks.collection=true;
 await b.fill('input[aria-label="Search your products"]','Pink');await settle();
 await b.click('View Product');await b.wait("document.body.innerText.includes('View Previous Analyses')");await settle();await b.evaluate("document.querySelector('[data-testid=stMain]').scrollTop=0");
 await b.screenshot(dir+'/product_workspace_desktop.png');checks.product_details=true;
 await b.click('View Previous Analyses');await b.wait("document.body.innerText.includes('Your previous outlooks and decisions')");await settle(1500);
 await b.evaluate("document.querySelector('[data-testid=stMain]').scrollTop=0");await b.screenshot(dir+'/analyses_desktop.png');checks.archive=true;
 await b.click('Open analysis');await b.wait("document.body.innerText.includes('Expected four-week demand')");checks.reopen_without_processing=!(await b.text()).includes('Product Intelligence Studio');
 await b.send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
 await b.click('More','summary');await b.click('My Collection');await b.wait("document.body.innerText.includes('A personal lookbook')");await settle();
 // Return from any retained product detail before recording the lookbook.
 if((await b.text()).includes('Back to collection'))await b.click('← Back to collection');await settle();
 await b.evaluate("document.querySelector('[data-testid=stMain]').scrollTop=0");await b.screenshot(dir+'/collection_mobile.png');checks.mobile_no_overflow=await b.evaluate('document.documentElement.scrollWidth<=innerWidth');
 await writeFile(dir+'/browser_results.json',JSON.stringify({status:'PASS',checks},null,2));
}catch(error){await b.screenshot(dir+'/failure.png');await writeFile(dir+'/browser_results.json',JSON.stringify({status:'FAIL',checks,error:String(error)},null,2));throw error;}finally{b.close();}
