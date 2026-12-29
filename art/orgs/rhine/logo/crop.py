from PIL import Image
import sys
R='references/near/columbia/rhine-pv/'; F=sys.argv[1]
b=Image.open('references/near/dadi-xunlv/pages/6_003.jpg').convert('RGB')
e=b.crop((1220,310,1640,560)); e.resize((1680,1000),3).save(F+'/emb.png')
w=b.crop((195,315,935,520)); w.resize((1850,512),3).save(F+'/word.png')
p=Image.open('references/near/dadi-xunlv/pages/6_007.jpg').convert('RGB')
p.crop((730,1530,1080,1940)).resize((1400,1640),3).save(F+'/bk_cmpt.png')
im=Image.new('RGB',(1500,1500))
B=dict(stru=(365,1300,590,1565),orig=(700,1185,930,1450),eco=(365,1590,590,1855),nrg=(365,1880,590,2145),scien=(700,2015,930,2280),de=(1215,1165,1445,1430),bsn=(1215,1455,1445,1720),eng=(1215,1745,1445,2010),hri=(1215,2035,1445,2300))
for i,(k,q) in enumerate(B.items()):
    c=p.crop(q); c=c.resize((round(c.width*2.17),round(c.height*2.17)),3); im.paste(c,((i%3)*500,(i//3)*500))
im.save(F+'/bk_all.png')
