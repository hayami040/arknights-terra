import sys
from PIL import Image
i=Image.open(sys.argv[1]).convert('RGBA');b=Image.new('RGBA',i.size,sys.argv[3]);b.alpha_composite(i);b.convert('RGB').save(sys.argv[2])
