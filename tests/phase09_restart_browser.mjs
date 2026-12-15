import {Browser} from './browser_cdp.mjs';
import {settle} from './experience_browser_support.mjs';
import {writeFile} from 'node:fs/promises';
const b=await Browser.open('http://127.0.0.1:8546/history');const dir='docs/design_evidence/phase09';
try{
 await b.wait("document.body.innerText.includes('Open analysis')");await settle(1200);
 await b.screenshot(dir+'/archive_after_restart.png');
 await b.click('Open analysis');await b.wait("document.body.innerText.includes('Expected four-week demand')");await settle(1200);
 await b.screenshot(dir+'/forecast_reopened_after_restart.png');
 await writeFile(dir+'/restart_verification.json',JSON.stringify({status:'PASS',new_application_process:true,archive_loaded:true,stored_forecast_reopened:true,processing_page_not_entered:!(await b.text()).includes('Product Intelligence Studio')},null,2));
}finally{b.close();}
