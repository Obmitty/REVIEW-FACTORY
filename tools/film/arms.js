/* finds arms that go where no arm goes: raised behind the back, or whirling. __ARM.rep() at the end. Corin and Elin, whenever they are in play or in a scene */
(()=>{const S0=window.__step;if(!S0||S0.arm)return;const M=window.__ARM={ev:{},t:0},v=new THREE.Vector3(),q=new THREE.Quaternion(),pv=new Map();
const look=()=>{const PR=__PRO;if(!PR||!PR.hm)return;M.t+=.033;const m=PR.hm(),L=[['C0',m.L],['C1',m.R]],E=PR.npcs&&PR.npcs.elin;if(E&&E.n&&E.n.arms&&E.g.visible)L.push(['E0',E.n.arms[0]],['E1',E.n.arms[1]]);const id=PR.D&&PR.D.on&&PR.D.id||'',cur=window.__AN&&__AN.cur?__AN.cur():'',sc=(window.__SCN||'')+'|'+id+'|'+cur;
for(const [k,a] of L){if(!a||!a.sh)continue;v.set(0,-1,0).applyQuaternion(a.sh.quaternion);const p=pv.get(k),back=v.z<-.30&&v.y>-.10,w=p?p.angleTo(a.sh.quaternion)/.033:0;if(!p)pv.set(k,a.sh.quaternion.clone());else p.copy(a.sh.quaternion);
const add=(n,x)=>{const K=n+' '+k+' '+sc,e=M.ev[K]||(M.ev[K]={n:0,w:0,t:+M.t.toFixed(1)});e.n++;if(x>e.w){e.w=+x.toFixed(2);e.v=[v.x,v.y,v.z].map(z=>+z.toFixed(2));}};
if(back)add('BACK',v.y+1);if(w>20&&p)add('WHIRL',w);}};
window.__step=async function(dt){const r=await S0.call(this,dt);try{look();}catch(e){M.err=String(e.stack).slice(0,300);}return r;};window.__step.arm=1;M.rep=()=>Object.entries(M.ev).sort((a,b)=>b[1].n-a[1].n).map(([k,e])=>k+' '+JSON.stringify(e));})();
