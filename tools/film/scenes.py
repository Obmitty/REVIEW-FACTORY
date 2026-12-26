"""scenes.py REPO OUT [ids|-] [every]: plays the menu's cutscenes (PRO.watch) one after another on a stepped clock, checks that each starts, ends and comes back to the list, and keeps a frame every few seconds in OUT/<id>_<n>.jpg.
Choose the pictures for img/scenes/<id>.jpg from those (480x270). Same machinery as film.py."""
import sys,os
A=sys.argv;ids=A[3] if len(A)>3 else '-';every=float(A[4]) if len(A)>4 else 4
R0=os.path.dirname(os.path.abspath(__file__));src=open(R0+'/film.py').read();k=src.index("    T0=time.time();pg.goto(")
sys.argv=['film.py',A[1],A[2],'--w','480','--h','270','--lvl','2'];__file__=R0+'/film.py'
BODY='''
    T0=time.time();pg.goto('http://127.0.0.1:%d/index.html'%port,wait_until='domcontentloaded');pg.evaluate(DRV)
    pg.evaluate("async()=>{for(let i=0;i<20;i++)await __step(33);window.__LV=2;}")
    L=pg.evaluate("__PRO.WSC.flatMap(g=>g[1].map(s=>s.id))");L=L if IDS=='-' else IDS.split(',')
    pg.evaluate("()=>{__PRO.scenes();localStorage.setItem('wfBag','{}');window.__LS=JSON.stringify(localStorage);}")
    for id in L:
        w=time.time();e0=pg.evaluate("__ERR.length");pg.evaluate("i=>{__PRO.watch(i)}",id);t0=pg.evaluate("__VT()");nx=None;n=0;veil=0;v0=None
        while True:
            s=pg.evaluate("""async()=>{const PR=__PRO;for(let i=0;i<8;i++){if(PR.D.on&&PR.D.choice&&!(window.__cw>__VT())){window.__cw=__VT()+3000;const b=PR.ui.ch.children[0];b&&b.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));}await __step(33);if(!PR.WT.s)break;}return {t:__VT(),s:!!PR.WT.s,v:!!PR.WT.von,run:PR.WT.run};}""")
            if not s['s']:break
            if s['v']:
                if s['t']-t0>90000 and v0 is None or s['t']-t0>600000:print('STUCK',id,pg.evaluate("__st()"),flush=True);pg.evaluate("__PRO.WT.b.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}))");break
                if s['run'] and v0 is None:time.sleep(.02)
                continue
            if v0 is None:v0=s['t'];nx=v0+1500
            if s['t']>=nx:
                nx=s['t']+EVERY*1000;d=pg.evaluate("async()=>{__DRAW=1;await __step(33);__DRAW=0;return __grab();}");open('%s/%s_%02d.jpg'%(a.out,id,n),'wb').write(base64.b64decode(d.split(',')[1]));n+=1
            if s['t']-t0>600000:print('LONG',id,flush=True);pg.evaluate("__PRO.WT.b.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}))");break
        s=pg.evaluate("()=>({t:__VT(),on:__PRO.on,menu:document.getElementById('menu').style.display,list:__PRO.WT.el.style.display,ls:JSON.stringify(localStorage)===window.__LS,er:__ERR.slice(%d).map(e=>e.slice(0,260))})"%e0)
        print(id,'ready',round(((v0 or s['t'])-t0)/1000,1),'plays',round((s['t']-(v0 or s['t']))/1000,1),'frames',n,'wall',round(time.time()-w),'ok' if s['list']=='block' and not s['on'] and s['ls'] else 'BAD %s'%s,'ERR %d %s'%(len(s['er']),s['er'][:2]) if s['er'] else '',flush=True)
    b.close()
'''.replace('IDS',repr(ids)).replace('EVERY',repr(every))
exec(compile(src[:k]+BODY.lstrip('\n'),'scenes','exec'))
