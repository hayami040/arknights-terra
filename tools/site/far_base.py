"""重出一张“只有地、没有字和人”的远景底图，给走近那一下用。

为什么要它：定稿的远景是合成好的一张图，头像、国名、徽记、线都烤在里面。镜头推进去时它们会跟着放大
四到十几倍，满屏都是巨大的头像。有了底图，就能先把人和字淡掉，只让地面继续靠近。

做法：借用远景自己的合成脚本 art/e/terra_comp_e.py（不改它），读进源码后换掉三处：
  - 名单和线清空，国名、徽记不画；
  - 记录位置框的那个文件改写到临时目录，不碰 out/ 里的原件；
  - 国界那份数据原样用。

用法（在项目文件夹里；平常用 tools/site/build.sh --far，它依次跑这两条）：
  art/render.sh "$PWD/tools/site/_tmp/far.npz" --w 3200 --samples 80 --layout art/d/terra_d.json --world out/terra_world_d.npz --nopeople
  art/r.sh tools/site/far_base.py tools/site/_tmp/far.npz tools/site/far/base.png
"""
import json
import pathlib
import sys

PROJECT = pathlib.Path(__file__).resolve().parents[2]
COMPOSE = PROJECT / 'art/e/terra_comp_e.py'


def replaced(source, old, new):
    """换一处文字；原脚本改过、找不到这一处时立刻停下，不悄悄出一张错的图"""
    if source.count(old) != 1:
        raise SystemExit(f'远景合成脚本里找不到（或不止一处）这段，请核对：{old}')
    return source.replace(old, new)


def main():
    render, output = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
    scratch = PROJECT / 'tools/site/_tmp'

    # 名单和线清空的一份布局，其余（镜头、太阳、国家颜色、城灯）照旧
    layout = json.load(open(PROJECT / 'art/d/terra_d.json'))
    layout['people'], layout['ties'] = {}, []
    layout_file = scratch / 'far_base_layout.json'
    json.dump(layout, open(layout_file, 'w'), ensure_ascii=False)

    source = COMPOSE.read_text()
    source = replaced(source, "if q.get('ship'): continue", 'continue')                            # 不画徽记
    source = replaced(source, 'sorted(items, key=lambda z: z[2])', '[]')                            # 不画国名、头像
    source = replaced(source, "open(ROOT / 'out/terra_d_boxes.json', 'w')",
                      f"open({str(scratch / 'far_base_boxes.json')!r}, 'w')")                      # 不碰原来的位置框

    sys.argv = [str(COMPOSE), str(render), str(output), str(layout_file)]
    exec(compile(source, str(COMPOSE), 'exec'), {'__name__': '__main__', '__file__': str(COMPOSE)})


if __name__ == '__main__':
    main()
