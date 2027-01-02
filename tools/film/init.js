window.__GLC=1;
window.__PN=performance.now.bind(performance);
(()=>{const RT=setTimeout.bind(window);let V=1000,id=1;const T=new Map();let RAF=[];
let EPS=0;performance.now=()=>V+(EPS+=1e-4);const D0=1766600000000;Date.now=()=>D0+V;
window.setTimeout=(f,ms,...a)=>{const i=id++;T.set(i,{t:V+Math.max(1,ms||0),f:()=>f(...a),i});return i;};
window.setInterval=(f,ms,...a)=>{const i=id++;const p=Math.max(4,ms||0);T.set(i,{t:V+p,p,f:()=>f(...a),i});return i;};
window.clearTimeout=window.clearInterval=i=>{T.delete(i);};
window.requestAnimationFrame=f=>{const i=id++;RAF.push([i,f]);return i;};window.cancelAnimationFrame=i=>{RAF=RAF.filter(r=>r[0]!==i);};
window.__DRAW=0;window.__LOG=[];window.__ERR=[];window.__VT=()=>V;
window.addEventListener('error',e=>__ERR.push('ERR '+e.message));const ce=console.error;console.error=(...a)=>{__ERR.push(a.map(x=>x&&x.stack||String(x)).join(' ').slice(0,700));ce(...a);};
const chan=new MessageChannel();let wk=[];chan.port1.onmessage=()=>{const w=wk;wk=[];w.forEach(f=>f());};const tick=()=>new Promise(r=>{wk.push(r);chan.port2.postMessage(0);});window.__tick=tick;window.__RT=RT;
window.__step=async(dt)=>{const to=V+dt;for(let g=0;g<4000;g++){let b=null;for(const q of T.values())if(q.t<=to&&(!b||q.t<b.t||(q.t===b.t&&q.i<b.i)))b=q;if(!b)break;V=Math.max(V,b.t);if(b.p)b.t+=b.p;else T.delete(b.i);try{b.f();}catch(e){console.error('timer',e);}if(g%8===7)await tick();}
 V=to;await tick();const R=RAF;RAF=[];R.forEach(([i,f])=>{try{f(V);}catch(e){console.error('raf',e);}});await tick();};
/* fetch: remember which voice a buffer is */
const F=window.fetch.bind(window);window.fetch=(u,o)=>F(u,o).then(r=>{const m=/([\w-]+)\.mp3/.exec(String(u));if(m){const ab=r.arrayBuffer.bind(r);r.arrayBuffer=()=>ab().then(b=>{b.__id=m[1];return b;});}return r;});
/* silent audio on the stepped clock */
const P=()=>{const o={value:0};['setValueAtTime','linearRampToValueAtTime','exponentialRampToValueAtTime','setTargetAtTime','cancelScheduledValues'].forEach(k=>o[k]=()=>o);return o;};
const node=()=>{const n={connect(){return n;},disconnect(){},start(){},stop(){}};['gain','frequency','Q','pan','delayTime','playbackRate','detune','threshold','ratio','attack','release','knee'].forEach(k=>n[k]=P());return n;};
class AC{constructor(){this.sampleRate=24000;this.state='running';this.destination=node();this.listener={};}get currentTime(){return V/1000;}resume(){return Promise.resolve();}suspend(){return Promise.resolve();}
createBuffer(c,l,s){const d=new Float32Array(Math.min(l,48000));return{duration:l/s,length:l,numberOfChannels:c,sampleRate:s,getChannelData:()=>d};}
decodeAudioData(b,ok){const r={id:b.__id,duration:(window.__DUR&&__DUR[b.__id])||60,getChannelData:()=>new Float32Array(8),length:8,numberOfChannels:1,sampleRate:24000};if(ok)ok(r);return Promise.resolve(r);}
createBufferSource(){const n=node();n.buffer=null;let tm;n.start=(t)=>{if(n.buffer&&n.buffer.id&&__DUR[n.buffer.id]){__LOG.push([V,'voice',n.buffer.id]);tm=window.setTimeout(()=>n.onended&&n.onended(),n.buffer.duration*1000);}};n.stop=()=>{};return n;}}
['createGain','createBiquadFilter','createOscillator','createStereoPanner','createDynamicsCompressor','createDelay','createWaveShaper','createConvolver','createPanner','createAnalyser'].forEach(k=>AC.prototype[k]=function(){return node();});
window.AudioContext=window.webkitAudioContext=AC;
/* draw only when asked */
Element.prototype.requestFullscreen=function(){return Promise.resolve();};
})();
