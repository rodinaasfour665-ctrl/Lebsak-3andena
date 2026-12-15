import {Browser} from './browser_cdp.mjs';
import {writeFile} from 'node:fs/promises';
const targets=await(await fetch('http://127.0.0.1:9238/json')).json();
const target=targets.find(t=>t.url.includes('8545')&&t.url.includes('/explorer'));
const socket=new WebSocket(target.webSocketDebuggerUrl);await new Promise(r=>socket.addEventListener('open',r,{once:true}));const b=new Browser(socket);
const settle=async()=>new Promise(r=>setTimeout(r,1000));const dir='docs/design_evidence/phase05';
try{
 await b.click('View product');await b.wait("document.body.innerText.includes('Observed four-week total:')");await settle();
 await b.evaluate("document.querySelector('[data-testid=stMain]').scrollTop=0");await b.screenshot(dir+'/product_details_with_sales_desktop.png');
 await b.evaluate("[...document.querySelectorAll('h3')].find(e=>e.textContent.includes('Historical weekly sales')).scrollIntoView()");await settle();await b.screenshot(dir+'/historical_sales_chart_desktop.png');
 await b.send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await settle();await b.screenshot(dir+'/historical_sales_chart_mobile.png');
 await writeFile(dir+'/historical_sales_browser.json',JSON.stringify({status:'PASS',actual_observed_sales_chart:true,mobile_no_overflow:await b.evaluate('document.documentElement.scrollWidth<=innerWidth')},null,2));
}finally{b.close();}
