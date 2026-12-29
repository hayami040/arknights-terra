"""和官方图上下左右并排。art/r.sh art/orgs/afterglow/compare.py 输出"""
import sys
from PIL import Image
R='references/orgs/afterglow/';O='out/orgs/afterglow/'
f=[R+'尘影余音_大厅差分_1.png',O+'wide_lit.png',R+'尘影余音_大厅差分_2.png',O+'wide_pick示意.png'];S=Image.new('RGB',(1930,1090),'#777')
for i,p in enumerate(f):S.paste(Image.open(p).convert('RGB').resize((960,540),1),(i%2*970,i//2*550))
S.save(sys.argv[1],quality=90)
