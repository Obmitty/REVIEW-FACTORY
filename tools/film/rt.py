import sys,os,json,time,threading,collections
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
repo=sys.argv[1];jobs=sys.argv[2].split(',');secs=float(sys.argv[3]) if len(sys.argv)>3 else 60;prof=False
R=repo+'/tools/film'
class H(SimpleHTTPRequestHandler):
    def __init__(s,*k,**w):super().__init__(*k,directory=repo,**w)
    def log_message(s,*k):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),H);port=srv.server_address[1];threading.Thread(target=srv.serve_forever,daemon=True).start()
INIT=r'''window.__DRAW=1;
(()=>{const G=WebGL2RenderingContext.prototype,S=window.__S={link:0,nlink:0,prog:0,tex:0,ntex:0,buf:0,bytes:0,draw:0,ndraw:0,read:0};
const w=(n,k,c)=>{const o=G[n];G[n]=function(...a){const t=performance.now(),r=o.apply(this,a);S[k]+=performance.now()-t;if(c)S[c]++;return r;};};
w('linkProgram','link','nlink');w('compileShader','link');w('getProgramParameter','prog');w('getShaderParameter','prog');w('getProgramInfoLog','prog');w('texImage2D','tex','ntex');w('texSubImage2D','tex');w('generateMipmap','tex');w('bufferData','buf');w('drawElements','draw','ndraw');w('drawArrays','draw','ndraw');w('drawElementsInstanced','draw','ndraw');w('readPixels','read');
window.__L=[];let l=performance.now(),p={...S};const snap=()=>{const t=performance.now(),d=t-l;if(d>150){const o={at:Math.round(l),d:Math.round(d)};for(const k in S){const v=Math.round(S[k]-p[k]);if(v>20||k==='nlink'&&v)o[k]=v;}const PR=window.__PRO;if(PR)o.on=[PR.on,PR.freeze,PR.ui&&PR.ui.black&&PR.ui.black.style.opacity].join();__L.push(o);}l=t;p={...S};requestAnimationFrame(snap);};requestAnimationFrame(snap);})();
'''
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required'])
    for job in jobs:
        ctx=b.new_context(viewport={'width':640,'height':360});pg=ctx.new_page()
        def rt(r):
            u=r.request.url
            if u.endswith('index.html'):return r.fulfill(body=html,content_type='text/html; charset=utf-8')
            if '127.0.0.1' in u:return r.continue_()
            for k in('three.min.js','OrbitControls.js','GLTFLoader.js','SkeletonUtils.js'):
                if u.endswith(k):return r.fulfill(path=R+'/'+k,content_type='text/javascript')
            return r.abort()
        html=open(repo+'/index.html',encoding='utf8').read().replace('if(!BMG)BMG=buildMapG();return BMP','if(!BMG){const g=buildMapG();window.__CH=[];let l=0,i=0;BMG={next(){const a=performance.now(),r=g.next();__CH.push([i++,l,Math.round(performance.now()-a)]);if(r.value!=null)l=r.value;return r;}};}return BMP')
        pg.route('**/*',rt);pg.on('pageerror',lambda e:print('PE',str(e)[:200]));pg.add_init_script(INIT)
        pg.on('framenavigated',lambda f:print('NAV',f.url[-40:]))
        pg.goto('http://127.0.0.1:%d/index.html'%port,wait_until='load');time.sleep(4)
        if prof:c=ctx.new_cdp_session(pg);c.send('Profiler.enable');c.send('Profiler.setSamplingInterval',{'interval':5000})
        seq=job.split('+')
        for s in seq:
            m,k=(s.split(':')+[''])[:2];print('==',s,flush=True);pg.evaluate("__L.length=0;__MODE.off()")
            if prof:c.send('Profiler.start')
            t0=time.time();z=pg.evaluate("performance.now()");pg.evaluate("([m,k])=>{__PRO.partGo(m,k||null)}",[m,k])
            for q in range(int(secs/6)):
                time.sleep(6)
                if q in (4,6,8,10,12,14,16,18):pg.screenshot(path='/home/claude/work/pf/s%s_%02d.png'%(sys.argv[5],q))
            L=pg.evaluate("__L.splice(0)");print('steps',pg.evaluate("(()=>{const c=window.__CH||[];return JSON.stringify([c.length,c.reduce((a,x)=>a+x[2],0),c.slice().sort((a,b)=>b[2]-a[2]).slice(0,16)])})()"));print('pso',pg.evaluate("JSON.stringify(window.__PSO||0)"));print('call',round(time.time()-t0-secs,1),'freezes>150ms',len(L),'sum',sum(x['d'] for x in L))
            for x in sorted(L,key=lambda x:-x['d'])[:14]:x['at']-=round(z);print('  ',json.dumps(x))
            if prof:
                P=c.send('Profiler.stop')['profile'];N={n['id']:n for n in P['nodes']};par={}
                for n in P['nodes']:
                    for q in n.get('children',[]):par[q]=n['id']
                self=collections.Counter();tot=collections.Counter()
                for i,d in zip(P['samples'],P['timeDeltas']):
                    n=N[i]['callFrame'];self[n['functionName']+':'+str(n['lineNumber'])]+=d;seen=set();j=i
                    while j:
                        f=N[j]['callFrame'];q=f['functionName']+':'+str(f['lineNumber'])
                        if q not in seen:tot[q]+=d;seen.add(q)
                        j=par.get(j)
                print(' SELF',[(k,round(v/1e6,1)) for k,v in self.most_common(18)]);print(' TOT',[(k,round(v/1e6,1)) for k,v in tot.most_common(60)])
        [time.sleep(0) or 0];print('HASH',json.dumps(pg.evaluate("(()=>{const V=__wf.VIL.filter(v=>v.x!=null).map(v=>v.id+Math.round(v.x)+','+Math.round(v.z)+','+(v.g?v.g.children.length:0));let h=0,n=0;const M=__ms();for(let x=-8000;x<8000;x+=97)for(let z=-8000;z<8000;z+=97){h=(h*31+Math.round(__SLV.hAt(x,z)*1000))|0;n++;}const T=__SLV.trees().flat();let t=0;T.forEach(q=>{t=(t*31+Math.round(q.x*100)+Math.round(q.z*100)*7+q.vid)|0;});return {h,n,trees:T.length,t,V:V.join('|'),kids:M.children.length};})()"))[:420]);print('ERR',pg.evaluate('window.__frErr||0'));pg.screenshot(path='/home/claude/work/pf/rt_'+sys.argv[5]+'.png')
        ctx.close()
    b.close()
