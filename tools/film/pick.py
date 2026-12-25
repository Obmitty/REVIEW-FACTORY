import sys,json
from PIL import Image,ImageDraw
d,out=sys.argv[1:3];ids=[int(x) for x in sys.argv[3].split(',')];c=int(sys.argv[4]) if len(sys.argv)>4 else 3;w=int(sys.argv[5]) if len(sys.argv)>5 else 620
L=[json.loads(l) for l in open(d+'/log.jsonl')]
ims=[Image.open(L[i]['f']) for i in ids];h=round(w*ims[0].height/ims[0].width)
S=Image.new('RGB',(c*w,-(-len(ids)//c)*h))
for k,m in enumerate(ims):S.paste(m.resize((w,h)),(k%c*w,k//c*h))
S.save(out,quality=88);print(S.size)
