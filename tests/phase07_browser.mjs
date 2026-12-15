import {attach,settle} from './experience_browser_support.mjs';
import {writeFile} from 'node:fs/promises';
const b=await attach();const dir='docs/design_evidence/phase07';const checks={};
try{
 await settle(1500);await b.click('Open Inventory Studio');
 try{await b.wait("document.body.innerText.includes('Your business inputs') || document.body.innerText.includes('Explore the trade-offs')",10000);}catch{await b.click('Open Inventory Studio');}
 await b.wait("document.body.innerText.includes('Explore the trade-offs')");
 if(!await b.evaluate("document.querySelector('input[type=checkbox]').checked"))await b.evaluate("document.querySelector('input[type=checkbox]').click()");
 await b.wait("document.body.innerText.includes('Your business inputs')");
 for(const [label,value] of [['Available budget (EGP, one product)','17500'],['Unit cost (EGP)','350'],['Selling price (EGP)','650'],['Salvage value (EGP)','100']]){await b.fill('input[aria-label="'+label+'"]',value);await settle();}
 await b.wait("document.body.innerText.includes('Experimental order') && document.querySelectorAll('.js-plotly-plot').length>0");await settle();
 await b.evaluate("document.querySelector('[data-testid=stMain]').scrollTop=0");await settle();await b.screenshot(dir+'/economic_desktop.png');checks.economic=true;
 await b.evaluate("[...document.querySelectorAll('label')].find(e=>e.innerText==='Availability Priority').click()");await settle(1500);
 await b.evaluate("document.querySelector('[data-testid=stMain]').scrollTop=0");await b.screenshot(dir+'/availability_desktop.png');checks.availability=true;
 await b.evaluate("[...document.querySelectorAll('label')].find(e=>e.innerText==='What-if Simulation').click()");await settle(1500);
 await b.fill('input[aria-label="Custom order quantity (units)"]','100');await settle(1500);
 await b.wait("document.body.innerText.includes('exceeds the available budget')");checks.infeasible_visible=true;
 await b.fill('input[aria-label="Custom order quantity (units)"]','3');await settle(1500);
 await b.click('Save scenario to My Analyses');await b.wait("document.body.innerText.includes('Scenario saved locally')");checks.scenario_saved=true;
 await b.evaluate("document.querySelector('[data-testid=stMain]').scrollTop=0");await b.screenshot(dir+'/what_if_desktop.png');checks.what_if=true;
 await b.send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await settle();await b.screenshot(dir+'/inventory_mobile.png');checks.mobile_no_overflow=await b.evaluate('document.documentElement.scrollWidth<=innerWidth');
 await writeFile(dir+'/browser_results.json',JSON.stringify({status:'PASS',checks},null,2));
}catch(error){await b.screenshot(dir+'/failure.png');await writeFile(dir+'/browser_results.json',JSON.stringify({status:'FAIL',checks,error:String(error)},null,2));throw error;}finally{b.close();}
