import sys
from PIL import Image
a,b,o=sys.argv[1:4];W=int(sys.argv[4]) if len(sys.argv)>4 else 900
i=[Image.open(p).convert('RGB') for p in (a,b)];i=[x.resize((W,round(x.height*W/x.width)),1) for x in i];S=Image.new('RGB',(W*2+8,max(x.height for x in i)),'white');S.paste(i[0],(0,0));S.paste(i[1],(W+8,0));S.save(o,quality=90)
