"""Loads pages through a server that redirects pictures to another domain, as githack does, and checks the surface atlas reaches the graphics card. Local: http://127.0.0.1:8791/index.html"""
import threading,sys
from http.server import SimpleHTTPRequestHandler as S,ThreadingHTTPServer as T
from playwright.sync_api import sync_playwright
R=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
class B(S):
    def __init__(s,*a):super().__init__(*a,directory=R)
    def end_headers(s):s.send_header('Access-Control-Allow-Origin','*');super().end_headers()
    def log_message(s,*a):pass
class A(B):
    def do_GET(s):
        if '.jpg' in s.path:s.send_response(301);s.send_header('Location','http://localhost:8792'+s.path);s.end_headers();return
        super().do_GET()
for p,h in((8791,A),(8792,B)):threading.Thread(target=T(('127.0.0.1',p),h).serve_forever,daemon=True).start()
JS='''async()=>{for(let i=0;i<200&&!window.WFLIB;i++)await new Promise(r=>setTimeout(r,100));WFLIB.txBuild();const X=WFLIB.TX;for(let i=0;i<80&&!X.ready2;i++)await new Promise(r=>setTimeout(r,100));
const c=document.createElement('canvas'),g=c.getContext('webgl2')||c.getContext('webgl');const t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);const o={ready:!!X.ready,ready2:!!X.ready2};try{g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,X.atlas.image);o.upload='ok';const d=X.atlas.image.getContext('2d').getImageData(100,3000,1,1).data;o.px=[...d];}catch(e){o.upload=e.name;}return o;}'''
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for u in sys.argv[1:]:
        pg=b.new_page(ignore_https_errors=False)
        try:pg.goto(u,wait_until='domcontentloaded',timeout=90000);print(u[-60:],pg.evaluate(JS),flush=True)
        except Exception as e:print(u[-60:],str(e)[:200])
        pg.close()
