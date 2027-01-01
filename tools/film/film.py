"""film.py REPO OUTDIR --from X --scenes a,b --every S --w W --h H --lvl N
Plays the story on a stepped clock, films cutscene frames."""
import sys,os,json,time,argparse,threading,base64,io
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw,ImageFont
R=os.path.dirname(os.path.abspath(__file__))
ap=argparse.ArgumentParser();ap.add_argument('repo');ap.add_argument('out');ap.add_argument('--start',default='pro');ap.add_argument('--jump',default='');ap.add_argument('--every',type=float,default=1.0)
ap.add_argument('--w',type=int,default=640);ap.add_argument('--h',type=int,default=360);ap.add_argument('--lvl',type=int,default=1);ap.add_argument('--until',default='');ap.add_argument('--max',type=float,default=900);ap.add_argument('--from_',default='');ap.add_argument('--skip',action='store_true');ap.add_argument('--nodraw',action='store_true');ap.add_argument('--pre',default='');ap.add_argument('--t0',type=float,default=0);ap.add_argument('--t1',type=float,default=1e9);ap.add_argument('--pr',type=float,default=1.3);ap.add_argument('--cu',default='');ap.add_argument('--js',default='');ap.add_argument('--mute',action='store_true');ap.add_argument('--shots',default='');ap.add_argument('--stop',default='');ap.add_argument('--dom',action='store_true')
a=ap.parse_args();os.makedirs(a.out,exist_ok=True)
class H(SimpleHTTPRequestHandler):
    def __init__(s,*k,**w):super().__init__(*k,directory=a.repo,**w)
    def log_message(s,*k):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),H);port=srv.server_address[1];threading.Thread(target=srv.serve_forever,daemon=True).start()
html=open(a.repo+'/index.html',encoding='utf8').read()
html=html.replace('window.__LGL=LGL;','window.__LGL=LGL;window.__SHT=SH;window.__MM=MM;',1)
html=html.replace("STR.t0=performance.now()","STR.t0=(window.__PN||(()=>performance.now()))()").replace("performance.now()-STR.t0","(window.__PN||(()=>performance.now()))()-STR.t0").replace("performance.now()-t0<1.6)","(window.__PN||(()=>performance.now()))()-GR.r0<1.6)").replace("const t0=performance.now();do{if(GR.job","GR.r0=(window.__PN||(()=>performance.now()))();do{if(GR.job")
html=html.replace("P.start=start;P.stop=stop;","P.start=start;P.stop=stop;P.goal=goal;P.interact=interact;P.hm=()=>({hero,head,torso,L:HARML,R,legL,legR});P.curA=()=>cur;P.PLX=PL;P.SCN={tearing,firstFight,brokenBridge,startM1,bridgeJob,theLetter,homeCome,goodbye,m1Run,houndFight,theTest,vision,waking};P.env=()=>({headOf,headPos,EL,HD,M1,SR,PL,mapCam,mapCtl,BR,BW,hw,HF});",1)
html=html.replace("function impBake(){","function impBake(){const d0=window.__DRAW;window.__DRAW=1;try{return impBake0();}finally{window.__DRAW=d0;}}function impBake0(){").replace("function bakeHouse(","window.__VMAT=vMat;window.__BAKE=bakeGroup;setTimeout(()=>{Object.defineProperty(window,`__VIX`,{get:()=>VI,configurable:true});window.__VARX=VAR;},0);window.__U=()=>U_;window.__VHL=()=>VH;window.__VG=()=>VGRID;window.__VB=(x,z,y)=>propBlock(x,z,y);window.__VIN=()=>VIN;window.__PR=()=>PROPS;window.__PV=()=>PV;window.__VC=()=>VCOL;window.__TR=()=>CT.flat();window.__TL=treeLod;window.__IB=()=>{IMP.ok=0;return [impBake(),LEAFT.ok,window.WFLIB.TX.ready,window.WFLIB.TX.ready2];};window.__TRI=()=>VI.map((v,i)=>[VAR[i].id.slice(5),v.a.geometry.attributes.position.count/3|0,v.b.geometry.attributes.position.count/3|0,(()=>{const t=v.b.geometry.attributes.tl;let n=0;for(let k=0;k<t.count;k+=3)if(t.getX(k)>32.5)n++;return n;})()]);window.__setPlay=setPlay;window.__H={hAt,ENV,get LGL(){return LGL;},GM,LMX,DECKS,treeBlock,lavaW,LVR,MS,vilFloorAt,TYPES,domAt,VIL,THREE,LK,regAt,cityBlock,mapScene};function bakeHouse(",1)
html=html.replace('P.RD=RD;','P.RD=RD;Object.defineProperty(window,"__qr",{get:()=>QR,configurable:true});',1)
html=html.replace("function person2(","window.__CA=castAny;function person2(",1)
html=html.replace("function wallViews(){","function wallViews(){window.__SNAP=1;setTimeout(()=>window.__SNAP=0,1);",1)
for n in ['tearing','inBetween','collapse','firstFight','brokenBridge','bridgeJob','theLetter','homeCome','goodbye','houndFight','theTest','vision','waking','echo1','echo2','echo3','joryGive','theTower','floors','bellFight','ringBell','afterBell','heraldCameo','bowRescue','bowScene','meetElin','everyTown','ownTown','theSquare','ferry','morvaneFeels','errand','maskFit']:
    assert html.count('async function %s('%n)==1,n
    i=html.index('async function %s('%n);j=html.index('{',html.index(')',i));html=html[:j+1]+"window.__SCN='%s';"%n+html[j+1:]
html=html.replace('prFloor(Math','(x=>%s)(Math'%a.pr)
libs={'three.min.js':'three.min.js','OrbitControls.js':'OrbitControls.js','GLTFLoader.js':'GLTFLoader.js','SkeletonUtils.js':'SkeletonUtils.js'}
DRV=r'''
window.__drv=(()=>{let lt=0,ch=0;return ()=>{const PR=window.__PRO;if(!PR||!PR.on)return;const D=PR.D,V=__VT(),E=PR.env();
 if(D.on&&D.choice){if(!ch)ch=V;if(V-ch>900){ch=0;document.querySelectorAll('button').forEach(()=>{});const b=PR.ui.ch.children[0];b&&b.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));}return;}
 if(D.on&&D.res&&!D.typing&&!D.auto){const v=D.aud;const done=!v||v.done||(!v.src&&V-D.t0>4000);if(done&&V-lt>450){lt=V;PR.ui.box.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));}return;}
 if(!D.typing&&!D.res)lt=V-150;
 if(PR.freeze||D.on)return;const PL=E.PL;
 E.SR.mons.forEach(q=>{if(!q.dead&&(q.st!=='crawl'))for(let i=0;i<20&&!q.dead;i++)__wfc.hitMon(q,50,1,0);});
 const M2=PR.M2,X=PR.m2dbg;if(M2&&M2.on){if(X.DV.on&&X.DV.on!=='c'&&window.BOT){BOT.auto();PL.hp=Math.max(PL.hp,60);return;}if(window.BOT)BOT.auto();if(X.BL.h&&M2.boss&&(!window.__KEEP)){M2.boss=false;M2.dead=true;X.BL.h.hp=0;X.BL.h.st='die';X.BL.h.t=0;}if(PR.canPull&&!PR.pulled)PR.pull();if(M2.st==='done'&&PR.closeMap)PR.closeMap();}
 if(E.M1.st==='boss'&&E.HD.r&&!E.HD.r.dead&&E.HD.r.st!=='die'&&E.HD.r.st!=='prowl'){const h=E.HD.r;h.hp=0;h.st='die';h.t=0;}
 PL.hp=100;
 const B=PR.BJ;if(B.on&&B.st==='work'&&V-(B._t||(B._t=V))>1500){B.trees.forEach(t=>t.st='gone');B.brought=B.N;B.done=B.N;B.cur=1;B.tgt=1;}
 const JJ=PR.jr;if(JJ&&JJ.JR.on&&E.M1.st==='done'){const p=JJ.jrAt(PL.pos.x,PL.pos.z),q=JJ.jrPt(Math.min(JJ.JR.len,p.s+(window.__JRV||3)));if(p.s<JJ.JR.len-2){PL.yaw=Math.atan2(q[0]-PL.pos.x,q[1]-PL.pos.z);PL.pos.x=q[0];PL.pos.z=q[1];}if(V-(window.__ia||0)>700){window.__ia=V;PR.interact();}if(PR.closeMap)PR.closeMap();return;}const g=PR.goal();if(g){const dx=g[0]-PL.pos.x,dz=g[2]-PL.pos.z,d=Math.hypot(dx,dz);const st=Math.min(d,d>30?1.6:0.5);if(E.M1.st==='shrine'&&!PR.freeze&&d<16){PL.pos.x=g[0];PL.pos.z=g[2];PL.y=g[1]-2.2;}else if(d>0.25){PL.pos.x+=dx/d*st;PL.pos.z+=dz/d*st;PL.yaw=Math.atan2(dx,dz);}}
 if(PR.canDash&&!PR.dashed&&E.M1.st==='wake'){PR.dashed=1;}
 if(E.M1.st==='done'&&PR.closeMap)PR.closeMap();
 if(V-(window.__ia||0)>700){window.__ia=V;PR.interact();}
}})();
window.__grab=()=>{const c=__R.domElement;const PR=__PRO,W=c.width,H=c.height;const k=document.createElement('canvas');k.width=W;k.height=H;const x=k.getContext('2d');if(c.style.filter)x.filter=c.style.filter;x.drawImage(c,0,0);x.filter='none';const U=PR.ui||{};const b=U.black?+U.black.style.opacity||0:0;
 if(U.dream&&U.dream.style.display!=='none')x.drawImage(U.dream,0,0,W,H);
 if(b>0){x.globalAlpha=b*0.75;x.fillStyle='#000';x.fillRect(0,0,W,H);x.globalAlpha=1;}return k.toDataURL('image/jpeg',0.82);};
window.__st=()=>{const PR=__PRO,E=PR.env?PR.env():{M1:{}};const D=PR.D;return {t:__VT(),on:PR.on,fr:!!(PR.freeze||PR.altR),scn:window.__SCN||'run',m1:(PR.M2&&PR.M2.on?(PR.M2.st==='done'?'m2done':PR.M2.st):E.M1.st)||'',stage:PR.stage,who:D.on?D.who:null,line:(D.on&&D.full)||'',id:window.__LOG.length?__LOG[__LOG.length-1][2]:'',shot:!!PR.shot,err:__ERR.length,cs:PR.ui?PR.ui.cs.style.display:''};};
'''
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    ctx=b.new_context(viewport={'width':a.w,'height':a.h},device_scale_factor=1);pg=ctx.new_page()
    def rt(r):
        u=r.request.url
        if u.startswith('http://127.0.0.1:%d/'%port):
            if u.split('?')[0].endswith('/') or 'index.html' in u: return r.fulfill(body=html,content_type='text/html; charset=utf-8')
            if a.mute and '/audio/' in u: return r.fulfill(status=404,body='')
            return r.continue_()
        for k in libs:
            if u.endswith(k): return r.fulfill(path=R+'/'+k,content_type='text/javascript')
        return r.abort()
    pg.route('**/*',rt)
    pg.on('pageerror',lambda e:print('PAGEERROR',str(e)[:400],(e.stack or '')[:600],flush=True))
    pg.add_init_script('window.__DUR='+open(R+'/dur.json').read()+';'+open(R+'/init.js').read())
    T0=time.time();pg.goto('http://127.0.0.1:%d/index.html'%port,wait_until='domcontentloaded');pg.evaluate(DRV)
    pg.evaluate('''async(l)=>{const V=document.getElementById('mPro');for(let i=0;i<20;i++)await __step(33);window.__LV=l;}''',a.lvl)
    pg.evaluate(open(R+'/bot.js').read());st={'pro':"PR.start()",'m1':"PR.startM1()",'br':"PR.startM1(true)",'m2':"PR.startM2()",'m6':"PR.m6From(window.PART||null);PR.startM6()",'m5':"PR.m5From(window.PART||null);PR.startM5()",'m4':"PR.m4From(window.PART||null);PR.startM4()",'m3':"PR.m3From(window.PART||null);PR.startM3()",'roam':"PR.m1From('done');PR.startM1(true)"}[a.start]
    pg.evaluate('()=>{const PR=window.__PRO;PR.fsOn();%s;%s}'%(a.pre,st))
    pg.evaluate('w=>{window.__WANT=w}',a.from_.split(',') if a.from_ else [])
    RUN='''async([n,dt,jump])=>{const t0=__VT();for(let i=0;i<n;i++){__drv();await __step(dt);if(jump&&!(window.__WANT&&__WANT.includes(window.__SCN))&&__PRO.freeze&&__PRO.ui&&__PRO.ui.cs.style.display!=='none'){__PRO.ui.cs.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));}else if(jump&&!(window.__WANT&&__WANT.includes(window.__SCN))&&__PRO.D.on&&__PRO.ui){__PRO.ui.skip.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));}if(jump&&window.__WANT&&__WANT.includes(window.__SCN))break;if(i%30===29)await new Promise(r=>__RT(r,0));}return __st();}'''
    # map build
    for i in range(400):
        s=pg.evaluate(RUN,[10,33,False]);time.sleep(0.05)
        if s['fr'] or s['shot'] or a.start in('m5','m6') and s['m1']=='m2done' or a.start=='roam' and s['m1']=='done' and i>25:break
    print('ready',round(time.time()-T0),s,flush=True)
    EK=set();frames=[];last=-1;n0=0;vt0=s['t'];filming=(not a.from_);seen=set();k=0
    dt=33;per=max(1,round(a.every*1000/dt))
    want=a.from_.split(',') if a.from_ else None
    log=open(a.out+'/log.jsonl','w')
    while True:
        cur=s['scn']+('' if s['scn']!='run' and s['scn']!='waking' else '')
        inw=(not want) or cur in want
        fast=not inw
        jump=a.skip or fast
        s=pg.evaluate(RUN,[(per-1) if not jump else 45,dt,jump])
        if s['err']>n0:
            for e in pg.evaluate('__ERR.slice(%d)'%n0):
                if e[:60] not in EK:EK.add(e[:60]);print('!!',s['scn'],e[:420],flush=True)
            n0=s['err']
        cur=s['scn'];inw=(not want) or cur in want
        if cur not in seen:seen.add(cur);print('scene',cur,'vt',round((s['t']-vt0)/1000,1),'wall',round(time.time()-T0),s['m1'],flush=True);scn0=s['t']
        rel=(s['t']-scn0)/1000
        if inw and not a.nodraw and not a.skip and (s['fr'] or cur=='inBetween') and a.t0<=rel<=a.t1:
            d=pg.evaluate('async()=>{const w='+(repr(a.cu) if a.cu!='spk' else '(__PRO.D.on&&__PRO.D.who)')+';if(w)__PRO.dbgCU(w,.4,.7);__DRAW=1;__drv();await __step(33);__DRAW=0;return [__grab(),__st()];}')
            s=d[1];fn='%s/%04d.jpg'%(a.out,k);pg.screenshot(path=fn,type='jpeg',quality=80,timeout=60000) if a.dom else open(fn,'wb').write(base64.b64decode(d[0].split(',')[1]));log.write(json.dumps(dict(s,f=fn,rel=rel))+'\n');log.flush();k+=1
        done=s['err']>60 or any('raf' in x for x in EK) or (a.until and a.until in seen and cur!=a.until) or (want and seen&set(want) and cur not in want and not(set(want)-seen)) or (want and rel>a.t1 and cur==want[-1])
        if a.stop and s['m1']==a.stop and not s['fr']:break
        if done or (s['m1']=='m2done' and not s['fr'] and a.start in('pro','m1','br','m2')) or (s['t']-vt0)/1000>a.max or not s['on']:break
    print(pg.evaluate('''()=>({w2:!!window.__w2t,lib:!!window.WFLIB,menu:document.getElementById('menu').style.display,busy:document.getElementById('busy').style.display,fr:__PRO.fr,ui:!!__PRO.ui,dream:__PRO.ui&&__PRO.ui.dream.style.display,wf:!!window.__wf,vil:window.__wf&&__wf.VIL.find(v=>v.id==='lake')&&Object.keys(__wf.VIL.find(v=>v.id==='lake'))+''})'''));JR_=pg.evaluate(open(a.js[1:]).read() if a.js[0]=='@' else a.js) if a.js else None
    if isinstance(JR_,dict):
        for n_,d_ in JR_.pop('imgs',[]):open('%s/%s.jpg'%(a.out,n_),'wb').write(base64.b64decode(d_.split(',')[1]))
    if a.js and a.dom:pg.screenshot(path=a.out+'/dom.jpg',type='jpeg',quality=80,timeout=60000)
    if a.js:print('JS',json.dumps(JR_) if not isinstance(JR_,str) else JR_)
    if a.shots:# stills: [[name, js, [camera x,y,z], [target x,y,z], steps]]; js runs first
        for nm,js,cp,ct,ns in json.load(open(a.shots)):
            d=pg.evaluate('''async([js,cp,ct,ns])=>{const PR=__PRO,E=PR.env();if(cp&&cp.length===3)PR.freeze=true;const V=c=>new THREE.Vector3(...c);const r=js?await (0,eval)('(async()=>{'+js+'})()'):null;if(cp&&cp.length===3)PR.shot={p:V(cp),t:V(ct)};for(let i=0;i<ns;i++){if(cp&&cp.length===3){PR.shot={p:V(cp),t:V(ct)};E.mapCam.position.copy(PR.shot.p);E.mapCtl.target.copy(PR.shot.t);}await __step(33);}__DRAW=1;await __step(33);__DRAW=0;return [__grab(),r];}''',[js,cp,ct,ns])
            open('%s/%s.jpg'%(a.out,nm),'wb').write(base64.b64decode(d[0].split(',')[1]));print('shot',nm,d[1],flush=True)
    print('END',s,'wall',round(time.time()-T0),'frames',k,flush=True);json.dump(pg.evaluate('__LOG'),open(a.out+'/voice.json','w'))
    b.close()
