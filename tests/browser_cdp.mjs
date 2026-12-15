// Isolated local browser test support. No npm dependencies or personal profile.
export class Browser {
  constructor(socket) {
    this.socket = socket;
    this.nextId = 0;
    this.pending = new Map();
    socket.addEventListener('message', ({data}) => {
      const response = JSON.parse(data);
      const pending = this.pending.get(response.id);
      if (pending) {
        this.pending.delete(response.id);
        response.error ? pending.reject(new Error(JSON.stringify(response.error))) : pending.resolve(response.result);
      }
    });
  }
  static async open(url) {
    const response = await fetch('http://127.0.0.1:9238/json/new?' + encodeURIComponent(url), {method:'PUT'});
    const target = await response.json();
    const socket = new WebSocket(target.webSocketDebuggerUrl);
    await new Promise((resolve,reject) => {socket.addEventListener('open',resolve,{once:true});socket.addEventListener('error',reject,{once:true});});
    const browser = new Browser(socket);
    await browser.send('Page.enable');
    await browser.send('Runtime.enable');
    await browser.send('Emulation.setDeviceMetricsOverride', {width:1440,height:1100,deviceScaleFactor:1,mobile:false});
    return browser;
  }
  async send(method, params={}) {
    const id = ++this.nextId;
    return new Promise((resolve,reject) => {
      const timer = setTimeout(() => {this.pending.delete(id); reject(new Error('CDP timeout: '+method));},20000);
      this.pending.set(id, {resolve:value=>{clearTimeout(timer);resolve(value);}, reject:error=>{clearTimeout(timer);reject(error);}});
      this.socket.send(JSON.stringify({id,method,params}));
    });
  }
  async evaluate(expression) {
    const result = await this.send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
    if (result.exceptionDetails) throw new Error(JSON.stringify(result.exceptionDetails));
    return result.result.value;
  }
  async wait(expression, timeout=60000) {
    const start=Date.now();
    while(Date.now()-start<timeout) {
      if(await this.evaluate(expression)) return;
      await new Promise(resolve=>setTimeout(resolve,250));
    }
    throw new Error('Browser condition timed out: '+expression);
  }
  async text() { return this.evaluate('document.body.innerText'); }
  async click(label, tag='button') {
    const exists=`(() => {const collect=(root)=>[...root.querySelectorAll('${tag}')].concat([...root.querySelectorAll('*')].flatMap(el=>el.shadowRoot?collect(el.shadowRoot):[]));return collect(document).some(el=>el.textContent.trim()===${JSON.stringify(label)} || el.textContent.trim().startsWith(${JSON.stringify(label)}));})()`;
    await this.wait(exists);
    const script=`(() => {const collect=(root)=>[...root.querySelectorAll('${tag}')].concat([...root.querySelectorAll('*')].flatMap(el=>el.shadowRoot?collect(el.shadowRoot):[]));const element=collect(document).find(el=>el.textContent.trim()===${JSON.stringify(label)} || el.textContent.trim().startsWith(${JSON.stringify(label)}));if(!element) throw new Error('Missing control '+${JSON.stringify(label)});element.click();return true;})()`;
    return this.evaluate(script);
  }
  async fill(selector, value) {
    await this.wait(`!!document.querySelector(${JSON.stringify(selector)})`);
    await this.evaluate(`document.querySelector(${JSON.stringify(selector)}).focus()`);
    await this.send('Input.dispatchKeyEvent',{type:'keyDown',key:'a',code:'KeyA',modifiers:2,windowsVirtualKeyCode:65});
    await this.send('Input.dispatchKeyEvent',{type:'keyUp',key:'a',code:'KeyA',modifiers:2,windowsVirtualKeyCode:65});
    await this.send('Input.insertText',{text:value});
    await this.send('Input.dispatchKeyEvent',{type:'keyDown',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
    await this.send('Input.dispatchKeyEvent',{type:'keyUp',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
    await new Promise(resolve=>setTimeout(resolve,700));
  }
  async screenshot(filename) {
    const {writeFile} = await import('node:fs/promises');
    const result=await this.send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});
    await writeFile(filename,Buffer.from(result.data,'base64'));
  }
  close(){this.socket.close();}
}
