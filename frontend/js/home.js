export default function({parentElement,setTriggerValue,data}) {
  const root=parentElement.querySelector('.lebsak-home') || parentElement;
  root.querySelectorAll('[data-route]').forEach(button=>{const route=data?.activeRoute||'home';const active=button.dataset.route===route||(button.dataset.route==='studio'&&['visual','processing','results'].includes(route));button.classList.toggle('is-active',active);if(active)button.setAttribute('aria-current','page');else button.removeAttribute('aria-current');});
  const scene=root.querySelector('.scene');
  const hero=root.querySelector('.hero');
  const media=window.matchMedia('(prefers-reduced-motion: reduce)');
  const controls=[];
  if(data?.font){
    if(!window.__lebsakFontPromise){const face=new FontFace('Cormorant Garamond','url('+data.font+')',{style:'italic',weight:'300 700'});window.__lebsakFontPromise=face.load().then(font=>document.fonts.add(font));}
    window.__lebsakFontPromise.then(()=>{if(root instanceof HTMLElement)root.dataset.fontReady='true';});
  }
  if(data?.signatureFont&&!window.__lebsakSignaturePromise){const face=new FontFace('Lebsak Signature','url('+data.signatureFont+')',{weight:'400 700'});window.__lebsakSignaturePromise=face.load().then(font=>document.fonts.add(font));}
  let paused=false, frame=0, x=0,y=0,tx=0,ty=0;
  function listen(el,event,fn){el.addEventListener(event,fn);controls.push(()=>el.removeEventListener(event,fn));}
  root.querySelectorAll('[data-route]').forEach(button=>listen(button,'click',()=>{root.querySelectorAll('details[open]').forEach(menu=>menu.removeAttribute('open'));setTriggerValue('action',button.dataset.route);}));
  root.querySelectorAll('[data-about]').forEach(button=>listen(button,'click',()=>{
    const about=root.querySelector('#about');
    if(about)about.scrollIntoView({behavior:media.matches?'instant':'smooth',block:'start'});
    else setTriggerValue('action','about');
  }));
  const pause=root.querySelector('.motion-control');
  if(pause)listen(pause,'click',()=>{paused=!paused;root.classList.toggle('paused',paused);pause.setAttribute('aria-pressed',String(paused));pause.innerHTML=(paused?'Resume motion <span>▶</span>':'Pause motion <span>Ⅱ</span>');if(paused){cancelAnimationFrame(frame);frame=0;scene?.style.setProperty('--pointer-x','0');scene?.style.setProperty('--pointer-y','0');}else animate();});
  function animate(){frame=0;if(paused||media.matches||document.hidden||!hero)return; x+=(tx-x)*.045;y+=(ty-y)*.045;scene.style.setProperty('--pointer-x',x.toFixed(4));scene.style.setProperty('--pointer-y',y.toFixed(4));if(Math.abs(tx-x)+Math.abs(ty-y)>.0005)frame=requestAnimationFrame(animate);}
  if(hero){listen(hero,'pointermove',e=>{if(e.pointerType==='touch')return;const r=hero.getBoundingClientRect();tx=(e.clientX-r.left)/r.width-.5;ty=(e.clientY-r.top)/r.height-.5;if(!frame)animate();});listen(hero,'pointerleave',()=>{tx=0;ty=0;if(!frame)animate();});}
  listen(document,'visibilitychange',()=>{cancelAnimationFrame(frame);frame=0;if(!document.hidden)animate();});
  const motionChange=()=>{cancelAnimationFrame(frame);frame=0;scene?.style.setProperty('--pointer-x','0');scene?.style.setProperty('--pointer-y','0');animate();};
  media.addEventListener('change',motionChange);controls.push(()=>media.removeEventListener('change',motionChange));
  root.querySelectorAll('[data-product]').forEach(button=>listen(button,'click',()=>{
    const product=data.products[button.dataset.product];
    root.querySelectorAll('[data-product]').forEach(el=>{el.classList.toggle('active',el===button);el.setAttribute('aria-pressed',String(el===button));});
    const image=root.querySelector('#featured-image');image.src=product.image;image.alt=product.title;
    root.querySelector('#featured-title').textContent=product.title;root.querySelector('#featured-category').textContent='CATEGORY  '+product.category;
  }));
  if(data?.scrollAbout)requestAnimationFrame(()=>root.querySelector('#about')?.scrollIntoView({behavior:'instant'}));
  animate();
  const observer=hero?new IntersectionObserver(([entry])=>root.classList.toggle('offscreen',!entry.isIntersecting)):null;
  if(observer)observer.observe(hero);
  return ()=>{cancelAnimationFrame(frame);observer?.disconnect();controls.forEach(cleanup=>cleanup());};
}
