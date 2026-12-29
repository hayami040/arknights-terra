"""把几张图拼成一张总表。用法：art/r.sh tools/site/sheet.py 输出 列数 每格宽 图1 图2 …"""
import sys

from PIL import Image

out, columns, width = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
pictures = [Image.open(p).convert('RGB') for p in sys.argv[4:]]
pictures = [p.resize((width, round(p.height * width / p.width)), Image.LANCZOS) for p in pictures]
height = max(p.height for p in pictures)
sheet = Image.new('RGB', (columns * (width + 6), -(-len(pictures) // columns) * (height + 6)), (200, 60, 160))
for i, picture in enumerate(pictures):
    sheet.paste(picture, ((i % columns) * (width + 6) + 3, (i // columns) * (height + 6) + 3))
sheet.save(out)
