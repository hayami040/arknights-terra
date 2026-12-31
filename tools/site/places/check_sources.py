#!/usr/bin/env python3
"""核对建筑档案：每条摘录是不是逐字出现在原文里；介绍的每一句有没有标依据，写到的年份依据里有没有，引号里的原句（9 个字以上）是不是逐字。

用法（在项目文件夹里）：
  python3 -I tools/site/places/check_sources.py              # 二十国全查
  python3 -I tools/site/places/check_sources.py columbia     # 只查一国
  加 --break：故意改坏一条，用来确认真的会报错（预期多报 1 条）

出处的写法：
  书/5_123            《大地巡旅》的一页（references/near/dadi-xunlv/ocr/5_123.txt）
  本地/story2/xx.wiki  research/raw/ 里的游戏原文
  取回/xx.wiki         research/buildings/raw/ 里新取的 PRTS 页面
"""
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve()
PROJECT = HERE.parents[3]
sys.path.insert(0, str(HERE.parent))
import texts  # noqa: E402
from book_text import OCR, columns  # noqa: E402

DATA = PROJECT / 'research/buildings'
ROOTS = {'本地': PROJECT / 'research/raw', '取回': DATA / 'raw'}
NATIONS = ('aegir bolivar columbia higashi iberia kazdel kazimierz kjerag laterano leithanien minos rhodes '
           'rim-billiton sami sargon siesta siracusa ursus victoria yan').split()
cache = {}


def norm(text):
    text = re.sub(r"'''?|<[^>]+>|\{\{[^{}|]*\|([^{}]*)\}\}", lambda m: m.group(1) or '', text)
    return re.sub(r'[\s\u3000\u202f“”"「」‘’\'…—\-~～•]+', '', text)


def same(text):
    """书的识别文字常把“莱”认成“菜”、“乌”认成“鸟”，比之前统一"""
    return text.replace('菜', '莱').replace('鸟', '乌')


def original(src):
    """出处 → 几段规整过的原文；摘录要整条落在其中一段里。书按栏分段，免得正文和页边的字串在一起"""
    if src not in cache:
        kind, _, rest = src.partition('/')
        if kind == '书':
            path = OCR / f'{rest}.txt'
            cache[src] = [norm(''.join(c)) for c in columns(path)] if path.is_file() else None
        else:
            path = ROOTS.get(kind, DATA / '没有这种出处') / rest
            cache[src] = [norm(path.read_text(errors='ignore'))] if path.is_file() else None
    return cache[src]


def check_quote(where, ev, errors):
    quote, src = ev.get('q', ''), ev.get('src', '')
    if len(norm(quote)) < 6:
        errors.append(f'{where}：摘录太短或没有 | {quote!r}')
        return
    text = original(src)
    if text is None:
        errors.append(f'{where}：没有这个出处 | {src}')
    elif not any(norm(quote) in part for part in text):
        errors.append(f'{where}：原文里找不到 | {quote[:40]} | {src}')


def check_words(nation, places, errors):
    """介绍：每一句都标了依据，编号对得上，句子里的年份在依据的摘录或年份里找得到"""
    path, count = DATA / f'介绍/{nation}.txt', 0
    facts = {place['id']: place['facts'] for place in places}
    words = texts.read(path) if path.is_file() else {}
    for code in words.keys() - facts.keys():
        errors.append(f'{nation} 介绍：没有 {code} 这一处')
    for code in facts.keys() - words.keys():
        errors.append(f'{nation} {code}：没有介绍')
    for code, own in words.items():
        for sentence, refs in own['claims']:
            count += 1
            where = f'{nation} {code}：{sentence[:24]}'
            if refs is None:
                continue
            if not refs:
                errors.append(f'{where}：这一句没有标依据')
                continue
            if max(refs) > len(facts[code]):
                errors.append(f'{where}：编号 {max(refs)} 超过了事实条数')
                continue
            basis = ''.join(str(facts[code][n - 1].get('when', '')) + ''.join(e['q'] for e in facts[code][n - 1]['ev']) for n in refs)
            for quote in re.findall(r'“([^”]{9,})”', sentence):
                sources = {e['src'] for fact in facts[code] for e in fact['ev']}
                if not any(same(norm(quote)).rstrip('。，') in same(part) for src in sources for part in original(src) or []):
                    errors.append(f'{where}：引号里的话原文里没有逐字的 | {quote[:30]}')
            for year in re.findall(r'(\d{3,4})年', sentence):
                if year not in basis:
                    errors.append(f'{where}：依据里没有 {year} 年')
    return count


def main():
    broken = '--break' in sys.argv
    wanted = [a for a in sys.argv[1:] if not a.startswith('--')] or NATIONS
    total, places, sentences, errors, missing = 0, 0, 0, [], []
    for nation in wanted:
        path = DATA / f'{nation}.json'
        if not path.is_file():
            missing.append(nation)
            continue
        own = json.loads(path.read_text())['places']
        sentences += check_words(nation, own, errors)
        for place in own:
            places += 1
            name = f"{nation} {place.get('name', '？')}"
            for key in ('id', 'name', 'facts'):
                if key not in place:
                    errors.append(f'{name}：缺字段 {key}')
            for i, fact in enumerate(place.get('facts', []), 1):
                if not fact.get('say') or not fact.get('ev'):
                    errors.append(f'{name} 第 {i} 条：没有写事实或没有依据')
                for ev in fact.get('ev', []):
                    if broken:
                        ev, broken = {**ev, 'q': '这句原文里一定没有' + ev['q']}, False
                    total += 1
                    check_quote(f'{name} 第 {i} 条', ev, errors)
    print(*errors, sep='\n')
    if missing:
        print('还没有资料：', *missing)
    print(f'{places} 处，摘录 {total} 条，介绍 {sentences} 句，错 {len(errors)}')
    raise SystemExit(bool(errors or missing))


if __name__ == '__main__':
    main()
