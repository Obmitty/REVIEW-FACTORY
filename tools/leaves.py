"""Leaf sheet for the trees: 4 x 2 clumps of 512 px -> tools/leaves.webp, pasted into index.html as LEAFIMG.
R = light and dark, G = where there is leaf, B = warm or cool leaf. Colour comes from the tree itself.
0 broad  1 small  2 petals  3 maple | 4 needle bough (stem at the left)  5 willow strand (stem at the top)  6 jungle  7 long blades"""
import cairocffi as C, math, random, sys, base64, re, io
from PIL import Image
S=512
def leaf(c,x,y,a,L,W,kind,lum,hue):
    c.save();c.translate(x,y);c.rotate(a)
    def path():
        if kind=='maple':
            for i,(t,l) in enumerate([(-1.25,.55),(-.62,.85),(0,1),(.62,.85),(1.25,.55)]):
                n=t+.31;p=(math.cos(t)*L*l,math.sin(t)*L*l*.92);
                if i==0:c.move_to(0,-L*.05)
                c.line_to(math.cos(t-.16)*L*l*.66,math.sin(t-.16)*L*l*.62);c.line_to(*p);c.line_to(math.cos(t+.16)*L*l*.66,math.sin(t+.16)*L*l*.62)
                if i<4:c.line_to(math.cos(n)*L*.40,math.sin(n)*L*.38)
            c.line_to(0,L*.05);c.close_path()
        elif kind=='petal':
            for k in range(5):
                t=k*2*math.pi/5;px,py=math.cos(t)*L*.52,math.sin(t)*L*.52
                c.save();c.translate(px,py);c.rotate(t);c.scale(L*.5,L*.40);c.new_sub_path();c.arc(0,0,1,0,7);c.restore()
        else:
            c.move_to(0,0);c.curve_to(L*.25,-W*.75,L*.68,-W*.62,L,0);c.curve_to(L*.68,W*.62,L*.25,W*.75,0,0);c.close_path()
    g=C.LinearGradient(0,-W*.6,0,W*.6) if kind not in('petal','maple') else C.RadialGradient(0,0,0,0,0,L)
    lo=max(0,lum-.10);hi=min(1,lum+.06)
    for t,v in((0,hi),(.49,hi-.02),(.51,lo),(1,lo+.02)) if kind not in('petal','maple') else ((0,lo),(.5,lum),(1,hi)):g.add_color_stop_rgba(t,v,1,hue,1)
    c.set_source(g);path();c.fill();c.restore()
def cell(fn,seed):
    s=C.ImageSurface(C.FORMAT_ARGB32,S,S);c=C.Context(s);random.seed(seed);fn(c);s.flush()
    im=Image.frombuffer('RGBA',(S,S),bytes(s.get_data()),'raw','BGRA',s.get_stride(),1).copy();bg=Image.new('RGB',(S,S),(150,0,120))
    # colour runs on under the edge, so far-off leaves keep no dark rim
    r,g,b,a=im.split();import PIL.ImageChops as K
    un=Image.merge('RGB',(r,a,b));al=a;out=bg.copy();out.paste(Image.merge('RGB',(r,g,b)),mask=al);R,G,B=out.split();return Image.merge('RGB',(R,a,B))
U=random.uniform
def clump(kind,n,L0,L1,wr,rad=.47):
    def f(c):
        items=[]
        for i in range(n):
            q=i/n;r=math.sqrt(U(0,1))*rad*S*(1-.12*q);a=U(0,6.283);k=1+.13*math.sin(a*3+1)+.09*math.sin(a*7+2);items.append((q,S/2+math.cos(a)*r*.80*k,S/2+math.sin(a)*r*.80*k,a+U(-1.0,1.0)))
        for q,x,y,a in items:
            L=U(L0,L1)*S;up=1-(y/S)
            m=L+6;x2=x+math.cos(a)*L;y2=y+math.sin(a)*L
            if not(6<x2<S-6 and 6<y2<S-6):a=math.atan2(S/2-y,S/2-x)+U(-.8,.8)
            leaf(c,x,y,a,L,L*wr,kind,min(.96,.34+.42*q+.20*up*q+U(-.05,.05)),U(.05,.95))
    return f
def needles(c):
    for q in range(3):
        for i in range(210):
            t=U(0,1)**.85;x=14+t*(S-110);y=S/2+math.sin(t*2.2)*14;sd=random.choice((-1,1));L=(1-t*.55)*U(.15,.31)*S;a=sd*U(.45,1.0);
            c.set_line_width(U(4.5,8));c.set_line_cap(C.LINE_CAP_ROUND);v=min(.95,.32+.24*q+U(-.06,.08)+(.06 if sd<0 else -.03));c.set_source_rgba(v,1,U(.1,.9),1);x2=min(S-8,x+math.cos(a)*L);y2=y+math.sin(a)*L*.95;c.move_to(x,y);c.curve_to(x+(x2-x)*.4,y+(y2-y)*.5,x2-6,y2-(y2-y)*.12,x2,y2);c.stroke()
    c.set_line_width(9);c.set_source_rgba(.25,1,.8,1);c.move_to(4,S/2);c.line_to(S*.55,S/2+10);c.stroke()
def willow(c):
    for s in range(7):
        x0=S*(.14+.12*s);w=U(-18,18);ph=U(0,6)
        ln=S*U(.72,.97)
        for q in range(2):
            for i in range(44):
                t=i/44;y=6+t*ln;x=x0+w*t+7*math.sin(t*5+ph);a=math.pi/2+random.choice((-1,1))*U(.25,.75);L=U(.07,.12)*S*(1-.35*t)
                if y+L<S-5:leaf(c,x,y,a,L,L*.30,'leaf',min(.95,.42+.30*q+.16*(1-t)+U(-.08,.08)),U(.1,.9))
def blades(c):
    for i in range(34):
        q=i/34;a=-math.pi/2+U(-1.35,1.35);L=S*U(.55,.86);leaf(c,S/2+U(-20,20),S*.95,a,min(L,S*.45/max(.01,abs(math.cos(a)))),S*.09,'leaf',.4+.5*q,U(.1,.9))
F=[clump('leaf',430,.085,.13,.46),clump('leaf',620,.055,.085,.52),clump('petal',360,.040,.058,1),clump('maple',300,.075,.115,1),needles,willow,clump('leaf',210,.15,.23,.42),blades]
sheet=Image.new('RGB',(S*4,S*2))
for i,f in enumerate(F):sheet.paste(cell(f,i+3),(i%4*S,i//4*S))
sheet=sheet.resize((1536,768),Image.LANCZOS)
b=io.BytesIO();sheet.save(b,'WEBP',quality=80,method=6);open('tools/leaves.webp','wb').write(b.getvalue());print(len(b.getvalue()))
if len(sys.argv)>1:sheet.resize((1000,500)).save(sys.argv[1],quality=85)
p='index.html';s=open(p,encoding='utf8').read();new="const LEAFIMG='data:image/webp;base64,"+base64.b64encode(b.getvalue()).decode()+"';"
if 'const LEAFIMG=' in s:s=re.sub(r"const LEAFIMG='[^']*';",lambda m:new,s,count=1);open(p,'w',encoding='utf8').write(s);print('pasted')
