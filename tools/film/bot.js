/* Plays Mission 2's dive, rooms and last lock with real key events (W A S D Shift Space X E F). Used by the tests and by film.py's story run.
   BOT.make(name) = generator; call BOT.tick() once a frame. BOT.log = what happened. */
window.BOT=(()=>{const down=new Set(),ev=(t,k)=>window.dispatchEvent(new KeyboardEvent(t,{key:k,bubbles:true,cancelable:true}));
const set=(k,v)=>{if(v&&!down.has(k)){down.add(k);ev('keydown',k);}else if(!v&&down.has(k)){down.delete(k);ev('keyup',k);}},clr=()=>[...down].forEach(k=>set(k,false)),press=k=>{ev('keydown',k);ev('keyup',k);};
const PR=__PRO,PL=()=>PR.PLX,X=()=>PR.m2dbg,DVY=300,V=()=>__VT();const sea=()=>{const r=X().DV.on==='sea'&&X().DV.rm;return r&&r.W?r:null;};const pos=()=>{const s=sea();if(s)return s.Lc(PL().pos.x,PL().y,PL().pos.z);const o=X().DV.g.position;return [PL().pos.x-o.x,PL().y-DVY,PL().pos.z-o.z];};
const B={log:[],cur:null,name:'',err:null};const say=(...a)=>{B.log.push([Math.round(V()/100)/10,...a].join(' '));};
const steer=(x,z,run)=>{const E=PR.env(),c=E.mapCam.position,t=E.mapCtl.target,cy=Math.atan2(c.x-t.x,c.z-t.z),p=pos(),a=Math.atan2(x-p[0],z-p[2])-(cy+Math.PI);const s0=sea(),q0=s0&&s0.W(x,0,z);const a1=q0?Math.atan2(q0[0]-PL().pos.x,q0[2]-PL().pos.z)-(cy+Math.PI):a;const f=Math.cos(a1),r=-Math.sin(a1);set('w',f>.38);set('s',f<-.38);set('d',r>.38);set('a',r<-.38);set('Shift',!!run);};
const idle=()=>!PR.freeze&&!PR.D.on;
/* swim or walk to a point; o.r = near enough, o.t = give up after so many ms */
function* go(x,y,z,o){o=o||{};const t0=V();let last=0;for(;;){if(!idle()){clr();yield;continue;}const p=pos(),d=Math.hypot(x-p[0],z-p[2]),dy=y==null||!PR.dv?0:y-p[1];if(d<(o.r||.45)&&Math.abs(dy)<(o.ry||.4))break;if(o.until&&o.until(p))break;if(V()-t0>(o.t||30000)){say('TIMEOUT going to',x,y,z,'at',p.map(v=>v.toFixed(1)));clr();return false;}
  if(d>.3)steer(x,z,o.run!==0);else{['w','a','s','d'].forEach(k=>set(k,false));}if(PR.dv){set(' ',dy>.2);set('x',dy<-.2);}else{set('x',false);set(' ',false);if(o.jump&&o.jump(p)&&V()-last>700){last=V();press(' ');}}yield;}
 if(!o.keep)clr();return true;}
function* wait(ms){const t0=V();while(V()-t0<ms)yield;}
function* free(){clr();yield* wait(150);let n=0;while(n<4){n=idle()?n+1:0;yield;}}
const label=()=>{const a=PR.ui&&PR.ui.act;return a&&a.style.display!=='none'?a.textContent:'';};
function* use(what){let k=0;while(!/\(E\)/.test(label())&&k++<60)yield;if(!/\(E\)/.test(label())){say('NO PROMPT for',what,pos().map(v=>v.toFixed(1)));return false;}say(what,label());press('e');yield* wait(200);yield* free();return true;}
function* face(x,z){steer(x,z,0);yield;yield;yield;clr();}
const R=()=>X().DV.rm;
/* the water has stopped moving, and what hangs in it has settled */function* settle(){while(R()&&R().wT!=null)yield;yield* wait(2200);yield* free();}
/* stand under a small bell's lifted mouth and strike */
function* ring(b,o){o=o||{};const q=[b.x+Math.sin(b.ry)*1.25*b.s,b.z+Math.cos(b.ry)*1.25*b.s];yield* go(q[0],null,q[1]+.3,{r:.35,run:0});const n=b.rung;let g=0;for(;;){if(!idle()){yield;continue;}if(o.wrong?b.st==='rest':b.open&&b.t>.25){yield* face(b.x,b.z);if(o.wrong||b.open){press('f');break;}}if(++g>500){say('bell never opened');return;}yield;}yield* wait(500);say('struck',b.key,'at',b.st,'rung',!!b.rung);yield* free();}
const S={
*sea(){const r=()=>R();while(!R()||R().key!=='sea'||!idle())yield;if(r().tw){yield* S.tower();return;}const P0=r().pods;for(let i=0;i<3;i++){const q=P0[i];if(i===1){yield* go(-3.5,2.6,-8.6,{r:1});while(X().AIR.v<.97)yield;yield* go(-11.5,2.2,-7.4,{r:.6});yield* go(-11.5,2.7,-17.2,{r:.5});while(X().AIR.v<.97)yield;}if(i===2){yield* go(-11.5,2.2,-7.4,{r:.6});yield* go(-4.4,3.2,-9.2,{r:.8});while(X().AIR.v<.97)yield;yield* go(1.5,2.8,-16.2,{r:.8});while(X().AIR.v<.97)yield;yield* go(8.5,5.6,-21,{r:1});yield* S.fight();yield* go(1.5,2.8,-16.2,{r:.8});while(X().AIR.v<.97)yield;yield* go(8.5,5.6,-21,{r:1});yield* go(11.8,5.2,-24,{r:.6});}yield* go(q.x,q.y-.2,q.z,{r:.5,until:()=>q.got});say('pod',i+1,q.got?'got':'MISSED','air',X().AIR.v.toFixed(2),'hp',Math.round(PL().hp));}
 yield* go(11.8,5.4,-22,{r:.8});yield* go(8.5,5.6,-21,{r:1});yield* go(1.5,2.8,-16.2,{r:.8});while(X().AIR.v<.97)yield;yield* go(3,8,-6,{r:1.4});yield* go(0,12.6,10,{r:1.2,ry:.8,until:()=>r()&&r().done});clr();},
*tower(){const g=R().gate();say('tower gate',g.map(v=>v.toFixed(1)));yield* go(g[0],g[1],g[2]+2.5,{r:.7,t:60000});yield* go(g[0],g[1],g[2],{r:.4,until:()=>!sea()||R().tw===2});clr();},
*wheel1(){yield* go(3.2,null,4.2,{r:.4});yield* use('wheel 1');yield* settle();},
*toLedge(){if(PR.dv){yield* go(1.0,2.9,-1.7,{r:.4});}yield* go(-1.4,2.9,-1.7,{r:.5});say('on raft',pos()[1].toFixed(2));yield* go(-4.3,null,-1.7,{r:.5,jump:p=>p[0]<-1.6&&p[1]<4});say('on ledge',pos()[1].toFixed(2));},
*wheel2(){yield* go(-4.5,PR.dv?5.0:null,-4.3,{r:.4});yield* use('wheel 2');yield* settle();},
*r1(){while(!R()||R().key!=='r1'||!idle())yield;yield* S.wheel1();yield* S.toLedge();yield* S.wheel2();yield* S.wheel2();say('door latched',!!R().latch);yield* S.wheel2();yield* S.exit1();},
*exit1(){if(PR.dv)yield* go(1.5,6.95,-1.2,{r:.6});yield* go(4.6,6.95,-3.4,{r:.5});say('on far ledge',pos()[1].toFixed(2));yield* go(4.6,null,-8,{until:()=>!R()||R().key!=='r1'||R().done,t:9000});clr();},
*lev1(){yield* go(-3.8,1.7,-2.2,{r:.5});yield* use('shutter 1');},*arch(){yield* go(-3.5,1.5,-6.6,{r:.5,t:7000});return yield* go(-3.5,1.6,-10.6,{r:.5,t:6000});},
*lev2(){yield* go(-3.9,3.7,-10.8,{r:.5});yield* use('shutter 2');},*lev3(){yield* go(3.9,3.7,-10.9,{r:.5});yield* use('shutter 3');},
*cross(){yield* go(2.3,5.0,-11.6,{r:.5,t:5000});return yield* go(2.3,5.1,-21.6,{r:.8,ry:2,t:9000});},
*r2(){while(!R()||R().key!=='r2'||!idle())yield;yield* S.lev1();yield* S.arch();yield* S.lev2();yield* S.lev3();say('crossed',yield* S.cross());yield* go(0,2.0,-22.2,{r:.5});yield* go(0,2.0,-25,{until:()=>!R()||R().key!=='r2'||R().done,t:9000});clr();},
*r3(){while(!R()||R().key!=='r3'||!idle())yield;yield* ring(R().b0);yield* wait(1500);yield* go(1.6,null,2.3,{r:.4});yield* go(1.2,null,1.0,{r:.4});yield* go(0,null,-1.8,{r:.5});yield* ring(R().bs[0]);yield* ring(R().bs[1]);yield* go(-2.2,null,-3,{r:.5});yield* ring(R().bs[2]);yield* go(2.6,null,-4,{r:.5});yield* go(2.4,null,-8,{r:.5});yield* S.exit3();},
*exit3(){yield* go(5.3,null,-8.6,{r:.5});yield* go(5.3,null,-12,{until:()=>!R()||R().key!=='r3'||R().done,t:9000});clr();},
*fight(){let n=0;while(X().DV.sw.some(q=>!q.dead)&&n++<1500){if(!idle()){yield;continue;}const p=pos(),s1=sea(),o=X().DV.g.position,L=q=>s1?s1.Lc(q.pos.x,q.y,q.pos.z):[q.pos.x-o.x,q.y-DVY,q.pos.z-o.z];let b=null,bd=99;for(const q of X().DV.sw){if(q.dead)continue;const w=L(q),d=Math.hypot(w[0]-p[0],w[1]-p[1],w[2]-p[2]);if(d<bd){bd=d;b=q;}}if(!b)break;const [x,y0,z]=L(b),y=y0+.6;if(bd>1.9)yield* go(x,y,z,{r:1.5,ry:1,t:900});else{yield* face(x,z);press('f');yield* wait(420);}}clr();say('fight over, hp',Math.round(PL().hp),'left',X().DV.sw.filter(q=>!q.dead).length);},
*door(i){while(!R()||R().key!=='hall'||!idle())yield;if(X().DV.sw.length)yield* S.fight();const q=[[-5.4,1.4,3.6,-9],[5.4,1.4,3.6,9],[-5.4,1.4,-3.6,-9]][i];if(i===2)yield* go(0,2,-1,{r:.8});yield* go(q[0],q[1],q[2],{r:.5});yield* go(q[3],q[1],q[2],{until:()=>R()&&R().go!=null||R()&&R().key!=='hall',t:9000});clr();},
*lwheel(){yield* go(-3.5,PR.dv?1:null,1.9,{r:.4});yield* use('hall wheel');yield* settle();},*llever(){yield* go(6.3,1.0,-1.2,{r:.5});yield* use('hall lever');},
*lbell(){yield* go(2.4,4.2,-3.4,{r:.5});yield* go(.75,4.1,-3.4,{r:.5});yield* face(-.6,-3.4);press('f');yield* wait(600);say('last bell, solved',!!R().sol);yield* free();},
*lock(){while(!R()||R().key!=='hall'||!R().lock||!idle())yield;yield* S.lwheel();yield* S.llever();yield* S.lbell();yield* go(0,null,-4,{r:.6});yield* go(0,null,-10,{until:()=>!R()||R().done,t:9000});clr();},
*shaft(){while(X().DV.on!=='a'||!idle())yield;yield* go(0,10.4,2,{r:.8});yield* go(-3,9,0,{r:.8});yield* go(-3.4,2,0,{r:.8});yield* go(3.4,-2,0,{r:.8});yield* go(3.4,-9,0,{r:.8});yield* go(0,-12.2,-2,{r:.6});yield* go(0,-12.2,-9,{until:()=>X().DV.on!=='a',t:9000});clr();}};
B.S=S;B.go=go;B.ring=ring;B.use=use;B.free=free;B.wait=wait;B.pos=pos;B.clr=clr;B.set=set;B.press=press;B.say=say;B.R=R;
B.run=async(g,max)=>{const t0=V();g=typeof g==='string'?S[g]():g;for(;;){let r;try{r=g.next();}catch(e){say('BOT ERROR',e.stack);clr();return false;}if(r.done){clr();return r.value===undefined?true:r.value;}if(V()-t0>(max||240000)){say('BOT OUT OF TIME',pos().map(v=>v.toFixed(1)));clr();return false;}if(B.each)B.each();await __step(33);}};
/* for the story run: pick the right part by itself */let au=null,ak='';B.auto=()=>{const M=PR.M2;if(!M||!M.on||!X().DV.on||X().DV.on==='c'){if(au){au=null;clr();}ak='';return false;}const r=X().DV.rm,k=X().DV.on==='a'?'shaft':r.key==='hall'?(r.lock?'lock':'door'+r.dr.findIndex(d=>d.to)):r.key;if(k==='door-1')return true;if(k!==ak){clr();ak=k;au=k.startsWith('door')?S.door(+k[4]):S[k]();}if(au){try{const q=au.next();if(q.done){au=null;ak='';}}catch(e){console.error('bot',e);au=null;}}return true;};
return B;})();
