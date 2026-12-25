import sys,json,os
from PIL import Image,ImageDraw,ImageFont
d,out=sys.argv[1],sys.argv[2];cols=int(sys.argv[3]) if len(sys.argv)>3 else 6;tw=int(sys.argv[4]) if len(sys.argv)>4 else 320
scn=sys.argv[5] if len(sys.argv)>5 else None;stp=int(sys.argv[6]) if len(sys.argv)>6 else 1
L=[json.loads(l) for l in open(d+'/log.jsonl')];L=[l for l in L if not scn or l['scn'] in scn.split(',')][::stp]
f=ImageFont.load_default();im=Image.open(L[0]['f']);th=round(tw*im.height/im.width)
rows=(len(L)+cols-1)//cols;S=Image.new('RGB',(cols*tw,rows*(th+12)))
D=ImageDraw.Draw(S)
for i,l in enumerate(L):
    x,y=i%cols*tw,i//cols*(th+12);S.paste(Image.open(l['f']).resize((tw,th)),(x,y));D.text((x+2,y+th),'%s %.1f %s'%(l['scn'][:9],l['rel'],((l['who'] or '')+': '+l['line'])[:int(tw/7)] if l['who'] else ''),font=f,fill=(255,230,120))
S.save(out,quality=80);print(S.size,len(L))
