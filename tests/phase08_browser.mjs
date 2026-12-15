import {attach,settle} from './experience_browser_support.mjs';
import {writeFile} from 'node:fs/promises';
const b=await attach();const dir='docs/design_evidence/phase08';const checks={};
try{
 await settle();
 if(!(await b.text()).includes('DEMAND INTELLIGENCE')){
  if((await b.text()).includes('Research & Scientific Insights')){await b.click('More','summary');await b.click('Product Insights');}
  else await b.click('Product Insights');
 }
 await b.wait("document.body.innerText.includes('DEMAND INTELLIGENCE')");await settle(1500);
 await b.evaluate("document.querySelector('[data-testid=stMain]').scrollTop=0");await b.screenshot(dir+'/product_insights_desktop.png');checks.product_insights=true;
 await b.wait("document.body.innerText.includes('Saved inventory scenario')");checks.saved_scenario=true;
 await b.click('Insights');await b.wait("document.body.innerText.includes('Research & Scientific Insights')");await settle(1500);
 await b.evaluate("document.querySelector('[data-testid=stMain]').scrollTop=0");await b.screenshot(dir+'/research_overview_desktop.png');checks.research=true;
 await b.evaluate("[...document.querySelectorAll('[role=tab]')].find(e=>e.textContent.includes('Recorded results')).click()");await settle(1500);await b.screenshot(dir+'/research_results_desktop.png');checks.recorded_results=true;
 await b.send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await settle();await b.screenshot(dir+'/research_mobile.png');checks.mobile_no_overflow=await b.evaluate('document.documentElement.scrollWidth<=innerWidth');
 await writeFile(dir+'/browser_results.json',JSON.stringify({status:'PASS',checks},null,2));
}catch(error){await b.screenshot(dir+'/failure.png');await writeFile(dir+'/browser_results.json',JSON.stringify({status:'FAIL',checks,error:String(error)},null,2));throw error;}finally{b.close();}
