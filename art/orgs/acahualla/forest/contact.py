"""把每个人的截图拼成总表：art/r.sh …/contact.py 输入文件夹 前缀 后缀 输出.jpg 几列 一格多宽 名字…"""
import sys; from PIL import Image
d, pre, suf, out, n, w = *sys.argv[1:5], int(sys.argv[5]), int(sys.argv[6]); I = [Image.open(f'{d}/{pre}_{q}{suf}.png').convert('RGB') for q in sys.argv[7:]]; h = round(I[0].height * w / I[0].width); r = -(-len(I) // n); T = Image.new('RGB', (n * (w + 8) - 8, r * (h + 8) - 8), 'white'); [T.paste(i.resize((w, h), Image.LANCZOS), ((k % n) * (w + 8), k // n * (h + 8))) for k, i in enumerate(I)]; T.save(out, quality=88); print(out, T.size)
