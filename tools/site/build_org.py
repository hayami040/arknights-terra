"""把一家组织的人和关系，从 research/factions/<国>.json 整理成它自己界面要的一份数据，顺手转头像；再把它登记到地图上。原始数据只读。

用法（在项目文件夹里）：
  art/r.sh tools/site/build_org.py <代号>        出这一家的数据，登记到地图。几个人同时各跑各的，互不影响
  art/r.sh tools/site/build_org.py --gather      只把各家的登记重新合一遍（移走了一家、或者普通建筑那边有变化时用）

手写的只有 tools/site/orgs/<代号>.json。人、介绍、概括、强度一律从关系文件里来，名单和分组照手写的那份。它里面写：
  id name place       代号、名字、在哪一国（国的代号）
  city building       建筑在近景上叫什么；它的代号（art/near/<国>/nation.json 里 cities 或 hamlets 的键，不写就按 city 找）
  colour              推进到最后化成的底色，三个 0～1 的数
  badge               近景上名字底下那枚徽记 { file, at: [横, 纵], width }，近景图像素；at、width 不写就放在名字正下方、宽 86
  sections            分成的几块 { 块的代号: { name, head?, … } }，head 是那块的头，可以没有；别的字段原样带给界面
  members             { 名字: 块的代号 }；不属于任何一块的写 null。块的头不用再写一遍
  guestOrder          不是头的人按什么次序排（头总在前面），或者所有人的次序；不写就照 members 的次序。没写到的排在后面
  fullNames           { 名字: 全名 }，可以没有；note 依据，给人看的
  extra               { 名字: { 任意字段 } }，这一家自己要给某个人多带的东西，原样并进 people，可以没有
  label               近景图上没有写名字的建筑才用：[左, 上, 右, 下] 名字放哪，近景图像素；地图会把 city 写在那里
  outline             轮廓不想用自动描的那一圈时手写，'M…L…Z'，近景图像素
  push                推进的快慢，不写就和莱茵一样，见 site/js/inner.js 的 NORMAL

产物：
  site/data/orgs/<代号>.json          这一家的界面用：
    id name place city sections  照抄；people  name、full 全名、why 一句介绍、section 在哪一块、head 是不是头、face 有没有头像
    ties     a、b、strength 1 最强、summary：两头都是自己人
    outside  a 自己人、b 外面的人、strength、summary、nation 他是哪国的、place 那国的代号、person 他在那国近景里有没有头像、face
  site/data/orgs/<代号>_entry.json    这一家的登记：地图靠它知道哪座建筑能点、怎么推进去
  site/data/orgs.json                 各家登记合在一起的，网页读这份；谁跑都会重新合一遍，不要手改
  site/data/places.json               普通建筑的简单档案有哪几国，见说明书“简单档案的接口”
"""
import fcntl
import json
import os
import pathlib
import re
import sys

from PIL import Image

PROJECT = pathlib.Path(__file__).resolve().parents[2]
FACES = PROJECT / 'references/people/avatar'
DATA = PROJECT / 'site/data'
ENEMIES = ('霜星', '爱国者')
# 代号会当成样式的类名和文件夹名，这几个地图自己在用
TAKEN = {'org', 'orgs', 'marks', 'nation', 'building', 'person', 'tie', 'caption', 'back', 'leave', 'lit', 'shown', 'badge', 'area', 'under', 'outline', 'name', 'spot', 'places', 'terra', 'full', 'none', 'core', 'glow', 'halo', 'hit', 'over'}


def load(path):
    return json.loads((PROJECT / path).read_text())


def write(path, value):
    """先写到旁边再换过去：网页正好在读、另一个人正好也在写，都不会读到半截"""
    path.parent.mkdir(parents=True, exist_ok=True)
    draft = path.with_name(f'.{path.name}.{os.getpid()}')
    draft.write_text(json.dumps(value, ensure_ascii=False, separators=(',', ':')))
    os.replace(draft, path)


def plan_of(code):
    file = PROJECT / f'tools/site/orgs/{code}.json'
    if not file.exists():
        raise SystemExit(f'没有 tools/site/orgs/{code}.json，先写这一家的名单')
    plan = json.loads(file.read_text())
    if plan['id'] != code:
        raise SystemExit(f'文件名是 {code}，里面 id 写的是 {plan["id"]}')
    if not re.fullmatch(r'[a-z][a-z0-9_-]*', code) or code in TAKEN or code in load('site/data/atlas.json')['places'] or code.endswith(('_push', '_entry')):
        raise SystemExit(f'代号 {code} 不能用：只能小写字母开头，不能和国的代号或地图自己的类名重')
    return plan


def people_of(plan, known):
    """名单和次序：各块的头、然后其余的人。名字写错、写重、关系文件里没有，都停下"""
    sections, members = plan.get('sections', {}), plan.get('members', {})
    head_of = {}
    for key, section in sections.items():
        if section.get('head'):
            if section['head'] in head_of:
                raise SystemExit(f'{section["head"]} 写成了两块的头')
            head_of[section['head']] = key
    for name in [*head_of, *members]:
        if name not in known:
            raise SystemExit(f'名单里的“{name}”不在 research/factions/{plan["place"]}.json 里')
    for name, key in members.items():
        if key is not None and key not in sections:
            raise SystemExit(f'{name} 写在“{key}”这一块，sections 里没有它')
        if name in head_of and key != head_of[name]:
            raise SystemExit(f'{name} 是“{head_of[name]}”的头，members 里又写在“{key}”')
    rest = [name for name in members if name not in head_of]
    guests = plan.get('guestOrder', rest)
    if sorted(guests) == sorted([*head_of, *rest]):            # 把头也写进去了：就照它排所有的人
        everyone = guests
    elif sorted(guests) == sorted(rest):
        everyone = [*head_of, *guests]
    elif len(set(guests)) == len(guests) and set(guests) < {*head_of, *rest}:
        everyone = [*head_of, *(n for n in guests if n not in head_of), *(n for n in rest if n not in guests)]
        print('提醒：guestOrder 没写全，没写到的排在后面，照 members 的次序')
    else:
        raise SystemExit(f'guestOrder 和 members 对不上，多了或少了：{set(guests) ^ set(rest) or "有人写了两遍"}')
    order = everyone
    for field in ('fullNames', 'extra'):
        stray = set(plan.get(field, {})) - set(order)
        if stray:
            raise SystemExit(f'{field} 里的 {stray} 不在名单里')
    # 头像有没有、介绍、全名都由脚本从关系文件里定，extra 盖不得：不然没有官方头像的人会被标成有
    for name, more in plan.get('extra', {}).items():
        clash = set(more) & {'name', 'full', 'why', 'section', 'head', 'face'}
        if clash:
            raise SystemExit(f'extra 里{name}的 {"、".join(sorted(clash))} 是脚本自己定的，不能写，删掉或换个名字')
    return order, {name: head_of.get(name) or members.get(name) for name in order}, head_of


def build(code, plan):
    source = load(f'research/factions/{plan["place"]}.json')
    places = load('site/data/atlas.json')['places']
    id_of = {place['name']: i for i, place in places.items()}
    shown = {(i, person['name']) for i, place in places.items() if i != 'terra' for person in place['people']}
    known = {p['name']: p for p in source['people']}
    order, section_of, head_of = people_of(plan, known)
    names = set(order)

    faces = PROJECT / f'site/orgs/{code}/people'
    faces.mkdir(parents=True, exist_ok=True)
    used = set()

    def face(name):
        """只用官方干员头像。例外只有霜星、爱国者：用官方敌人头像（用户 2026-12-27 定，只放这两位）。别的没有干员头像的人一律算没有"""
        file = next((f for f in (FACES / f'头像_{name}.png', *([FACES / f'头像_敌人_{name}.png'] if name in ENEMIES else [])) if f.exists()), None)
        if not (known.get(name, {}).get('avatar') and file):
            return False
        if name not in used:
            Image.open(file).convert('RGBA').save(faces / f'{name}.webp', quality=92, method=6)
            used.add(name)
        return True

    people = [{'name': name, 'full': plan.get('fullNames', {}).get(name, name), 'why': known[name]['why'],
               'section': section_of[name], 'head': name in head_of, 'face': face(name), **plan.get('extra', {}).get(name, {})} for name in order]
    ties, outside = [], []
    for tie in source['ties']:
        inside = [n for n in (tie['a'], tie['b']) if n in names]
        if not inside:
            continue
        if not tie.get('summary'):
            raise SystemExit(f'{tie["a"]}和{tie["b"]}没有概括')
        if len(inside) == 2:
            ties.append({'a': tie['a'], 'b': tie['b'], 'strength': tie['strength'], 'summary': tie['summary']})
            continue
        me, other = inside[0], tie['b'] if tie['a'] in names else tie['a']
        nation = known[other]['nation']
        outside.append({'a': me, 'b': other, 'strength': tie['strength'], 'summary': tie['summary'], 'nation': nation,
                        'place': id_of.get(nation), 'person': (id_of.get(nation), other) in shown, 'face': face(other)})
    ties.sort(key=lambda t: t['strength'])
    outside.sort(key=lambda t: (t['strength'], t['nation'] == source['nation']))
    result = {**{k: plan[k] for k in ('id', 'name', 'place', 'city')}, 'sections': plan.get('sections', {}), 'people': people, 'ties': ties, 'outside': outside}
    write(DATA / f'orgs/{code}.json', result)
    stray = {f.stem for f in faces.glob('*.webp')} - used
    print(f'{plan["name"]}：{len(people)} 人，互相 {len(ties)} 条线，和外面 {len(outside)} 条；头像 {len(used)} 张'
          + (f'；文件夹里多出来的头像：{"、".join(sorted(stray))}' if stray else ''))
    alone = [n for n in order if not any(n in (t['a'], t['b']) for t in ties)]
    if alone:
        print('提醒：这几位在这一家里一条线都没有：', '、'.join(alone))
    nowhere = sorted({t['b'] for t in outside if not t['place']})
    if nowhere:
        print('这些人的国家在地图上没有：', '、'.join(nowhere))


def boxes_touch(a, b):
    return min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])


def enter(code, plan):
    """这一家的登记。推进的镜头由 org_push.sh 写在 <代号>_push.json"""
    place, city = plan['place'], plan['city']
    file = DATA / f'orgs/{code}_push.json'
    if not file.exists():
        print(f'还没登记到地图上：缺 {file.relative_to(PROJECT)}。推进的图做好以后跑 tools/site/org_push.sh {code}，再跑一次这条')
        return
    for field, what in {'colour': '推进到最后化成的底色，三个 0～1 的数', 'badge': '近景上名字底下那枚徽记，{ "file": "orgs/' + code + '/badge.svg" }'}.items():
        if not plan.get(field):
            raise SystemExit(f'还没登记到地图上：tools/site/orgs/{code}.json 里缺 {field}（{what}）')
    push = json.loads(file.read_text())
    nation = load(f'art/near/{place}/nation.json')
    known = {**nation['cities'], **nation.get('hamlets', {})}
    building = plan.get('building') or next((c for c, q in known.items() if q.get('name') == city), None)
    if building not in known:
        raise SystemExit(f'不知道“{city}”是近景上哪一座，在 tools/site/orgs/{code}.json 里写 building，可选：{"、".join(known)}')
    boxes = load(f'out/near/{place}/boxes.json')['box']
    written = next((b['box'] for b in boxes if b['kind'] == '城名' and b['name'] == city), None)
    label = written or plan.get('label')
    if not label:
        raise SystemExit(f'近景图上没有写“{city}”，在 tools/site/orgs/{code}.json 里手写 label：[左, 上, 右, 下]，近景图像素；一个字约 34 像素宽、34 高')
    badge = {'at': None, 'width': 86, **plan['badge']}
    badge['at'] = badge['at'] or [round((label[0] + label[2]) / 2), round(label[3] + badge['width'] * .45)]
    (x, y), half = badge['at'], badge['width'] * .36              # 徽记的画布四边是空的，真正有东西的大约七成
    for b in boxes:
        if (b['kind'] in ('头像', '人名', '标题') or b['kind'] == '城名' and b['name'] != city) and boxes_touch((x - half, y - half, x + half, y + half), b['box']):
            print(f'提醒：徽记压住了近景上的{b["kind"]}“{b["name"]}”，在 badge.at 里挪一下')
        if not written and b['kind'] in ('头像', '人名', '标题', '城名') and boxes_touch(label, b['box']):
            print(f'提醒：手写的名字压住了近景上的{b["kind"]}“{b["name"]}”，挪一下 label')
    level = lambda q: {'target': q['target'], 'dist': q['dist'], 'f': q['f'], **({'depth': q['depth']} if 'depth' in q else {})}  # noqa: E731
    entry = {
        'id': code, 'name': plan['name'], 'place': place, 'placeName': load('site/data/atlas.json')['places'][place]['name'], 'city': city, 'building': building,
        'label': label, **({} if written else {'write': True}), 'outline': plan.get('outline') or push['outline'], 'badge': {k: badge[k] for k in ('file', 'at', 'width')},
        'push': {'groundZ': load(f'out/near/{place}/meta.json')['ground_z'], 'planeAt': push['planeAt'], 'colour': plan['colour'], **({'base': push['base']} if 'base' in push else {}), **({'nearDepth': push['nearDepth']} if 'nearDepth' in push else {}), **plan.get('push', {}),
                 'levels': [{'file': q['file'], **level(q)} for q in push['levels']], 'end': level(push['end'])},
    }
    write(DATA / f'orgs/{code}_entry.json', entry)


def gather():
    """各家的登记合成网页读的那一份。每家先写好自己那份再来合，合的时候排队：最后一个合的人一定看得到前面所有人的"""
    (PROJECT / 'tools/site/_tmp').mkdir(parents=True, exist_ok=True)
    with open(PROJECT / 'tools/site/_tmp/gather.lock', 'w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)                         # 程序一结束就自动放开，不会留下死锁
        result = {}
        for file in sorted((DATA / 'orgs').glob('*_entry.json')):
            entry = json.loads(file.read_text())
            code = entry['id']
            # 做到一半的不放上地图：别人的自测和用户看的网页都不受影响
            missing = [f for f in (f'site/orgs/{code}/{code}.js', f'site/orgs/{code}/{code}.css', f'site/data/orgs/{code}.json', f'site/{entry["badge"]["file"]}',
                                   *(f'site/{q["file"]}-{w}.webp' for q in entry['push']['levels'] for w in (1600, 2400, 3200))) if not (PROJECT / f).exists()]
            if missing:
                print(f'{entry["name"]}（{code}）还没做全，先不放上地图，缺：{"、".join(missing[:4])}{" 等" if len(missing) > 4 else ""}')
                continue
            other = next((c for c, e in result.items() if (e['place'], e['building']) == (entry['place'], entry['building'])), None)
            if other:
                print(f'{code} 和 {other} 接在同一座建筑上（{entry["city"]}），{code} 先不放上地图，改掉一家再跑')
                continue
            result[code] = entry
        write(DATA / 'orgs.json', result)
        # 普通建筑的简单档案：那边的入口文件在，就算接上了
        nations = sorted(f.stem for f in (DATA / 'places').glob('*.json')) if (PROJECT / 'site/places/places.js').exists() else []
        write(DATA / 'places.json', nations)
    print('能点的建筑：', '、'.join(q['city'] for q in result.values()) + (f'；有简单档案的 {len(nations)} 国' if nations else ''))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    if sys.argv[1] != '--gather':
        chosen = plan_of(sys.argv[1])
        build(sys.argv[1], chosen)
        enter(sys.argv[1], chosen)
    gather()
