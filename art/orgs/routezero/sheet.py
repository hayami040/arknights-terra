import sys
from PIL import Image
o,c,w,*f=sys.argv[1:];c,w=int(c),int(w);i=[Image.open(p).convert('RGB') for p in f];i=[x.resize((w,round(x.height*w/x.width)),1) for x in i];h=max(x.height for x in i);S=Image.new('RGB',(c*w,-(-len(i)//c)*h))
for k,x in enumerate(i):S.paste(x,(k%c*w,k//c*h))
S.save(o,quality=88)
