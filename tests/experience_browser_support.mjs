import {Browser} from './browser_cdp.mjs';
export async function attach(){
 const targets=await(await fetch('http://127.0.0.1:9238/json')).json();
 const target=targets.find(t=>t.url.includes('8546')&&!t.url.includes('/studio'));
 if(!target)throw new Error('No current local analysis browser session');
 const socket=new WebSocket(target.webSocketDebuggerUrl);await new Promise(r=>socket.addEventListener('open',r,{once:true}));
 const b=new Browser(socket);await b.send('Page.enable');await b.send('Runtime.enable');
 await b.send('Emulation.setDeviceMetricsOverride',{width:1440,height:1100,deviceScaleFactor:1,mobile:false});return b;
}
export async function settle(ms=1000){await new Promise(r=>setTimeout(r,ms));}
