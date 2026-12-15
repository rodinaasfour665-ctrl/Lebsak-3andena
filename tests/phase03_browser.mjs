// Dedicated local browser verification; all captures come from the live app.
import {Browser} from './browser_cdp.mjs';
import {mkdir,writeFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
import path from 'node:path';
const out=path.resolve('docs/design_evidence/phase03');await mkdir(out,{recursive:true});
const report={status:'IN_PROGRESS',viewports:[],checks:{},limitations:['Reconstructed raster layers are faithful derivatives, not lossless recovery of occluded source pixels.','Browser viewport captures and sequential motion frames; not a video or a full assistive-technology audit.']};
let b;
const root=`Array.from(document.querySelectorAll('*')).find(e=>e.shadowRoot?.querySelector('.lebsak-home'))?.shadowRoot`;
async function ready(){await b.wait(`!!(${root})`);await b.wait(`Array.from((${root}).querySelectorAll('img')).every(i=>i.complete && i.naturalWidth>0)`);await b.wait(`(${root}).querySelector('.lebsak-home').dataset.fontReady==='true'`);await new Promise(r=>setTimeout(r,600));}
async function css(selector,property){return b.evaluate(`getComputedStyle((${root}).querySelector(${JSON.stringify(selector)}))[${JSON.stringify(property)}]`);}
try{
 b=await Browser.open('http://127.0.0.1:8533');await ready();
 for(const [width,height] of [[1440,1100],[1280,960],[1024,900],[768,1024],[390,844]]){
  await b.send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
  await b.evaluate('window.scrollTo(0,0)');await new Promise(r=>setTimeout(r,600));
  const layout=await b.evaluate(`(()=>{const r=(${root});const nav=r.querySelector('nav').getBoundingClientRect();const panel=r.querySelector('.featured').getBoundingClientRect();return {document_width:document.documentElement.clientWidth,scroll_width:document.documentElement.scrollWidth,hero_width:r.querySelector('.hero').getBoundingClientRect().width,panel_width:panel.width,nav_width:nav.width}})()`);
  assert.ok(layout.scroll_width<=width+1);assert.ok(layout.panel_width>width*.75);
  await b.screenshot(path.join(out,'homepage_'+width+'.png'));report.viewports.push({width,height,...layout});
 }
 await b.send('Emulation.setDeviceMetricsOverride',{width:1440,height:1100,deviceScaleFactor:1,mobile:false});
 await b.evaluate('window.scrollTo(0,0)');await new Promise(r=>setTimeout(r,500));
 const names=['hoodie','sweater','trousers','jacket','bag'];
 const states=[];
 for(let n=0;n<3;n++){
  states.push(await b.evaluate(`(()=>{const r=(${root});return Object.fromEntries(${JSON.stringify(names)}.map(name=>{const s=getComputedStyle(r.querySelector('.'+name+' .float'));return [name,{transform:s.transform,duration:s.animationDuration,delay:s.animationDelay}]}))})()`));
  await b.screenshot(path.join(out,'motion_'+n+'.png'));await new Promise(r=>setTimeout(r,1100));
 }
 assert.equal(new Set(Object.values(states[0]).map(x=>x.duration)).size,5);
 for(const name of names)assert.notEqual(states[0][name].transform,states[1][name].transform);
 report.checks.independent_motion=states;
 await b.click('Pause motion');
 assert.equal(await css('.hoodie .float','animationPlayState'),'paused');
 await new Promise(r=>setTimeout(r,120));
 const paused=await css('.hoodie .float','transform');await new Promise(r=>setTimeout(r,700));
 assert.equal(await css('.hoodie .float','transform'),paused);report.checks.pause_control=true;
 await b.click('Resume motion');
 await b.send('Input.dispatchMouseEvent',{type:'mouseMoved',x:1220,y:400});await new Promise(r=>setTimeout(r,500));
 const parallax=await css('.hoodie','transform');assert.notEqual(parallax,'none');report.checks.pointer_parallax=parallax;
 await b.evaluate(`(${root}).querySelector('[data-product="trousers"]').click()`);
 assert.equal(await b.evaluate(`(${root}).querySelector('#featured-title').textContent`),'Charcoal Cargo Trousers');
 assert.ok((await b.evaluate(`(${root}).querySelector('#featured-image').alt`)).includes('Cargo'));
 await b.screenshot(path.join(out,'thumbnail_selection.png'));report.checks.thumbnail_updates_preview=true;
 await b.send('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});
 assert.equal(await css('.hoodie .float','animationName'),'none');assert.equal(await css('.hoodie','transform'),'none');
 report.checks.reduced_motion=true;
 await b.screenshot(path.join(out,'reduced_motion.png'));
 await b.send('Emulation.setEmulatedMedia',{features:[]});
 await b.click('Explore the Platform');
 await b.wait('!!document.querySelector("input[type=file]")');report.checks.primary_cta_to_studio=true;
 await b.click('Insights');await b.wait('document.body.innerText.includes("AI Research Center")');report.checks.insights_route=true;
 await b.click('Inventory');await b.wait('document.body.innerText.includes("Your next analysis starts here")');report.checks.inventory_guard=true;
 await b.click('What-if');await b.wait('document.body.innerText.includes("Your next analysis starts here")');report.checks.what_if_guard=true;
 await b.click('Home');await ready();
 await b.evaluate(`(${root}).querySelector('[data-about]').click()`);await new Promise(r=>setTimeout(r,800));
 assert.ok(await b.evaluate(`(${root}).querySelector('#about').getBoundingClientRect().top<300`));report.checks.about_section=true;
 await b.screenshot(path.join(out,'below_hero.png'));
 await b.click('More','summary');await b.click('Prediction History');
 await b.wait('location.pathname === "/history"');report.checks.history_menu_route=true;
 await b.click('More','summary');await b.click('Historical Explorer');
 await b.wait('location.pathname === "/explorer"');report.checks.explorer_menu_route=true;
 report.status='PASS';console.log('Phase 03 browser checks passed at five viewports, independent motion, pause, reduced motion, thumbnails and navigation.');
}catch(error){report.status='FAIL';report.error=String(error.stack||error);if(b)await b.screenshot(path.join(out,'failure.png')).catch(()=>{});console.error(error);process.exitCode=1;}
finally{b?.close();await writeFile(path.join(out,'browser_results.json'),JSON.stringify(report,null,2));}
