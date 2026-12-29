#!/usr/bin/env python3
"""从 PRTS 取页面原文，给建筑档案收资料用。一次只发一个请求，每次隔 1.5 秒；全体帮手最多 3 位同时在取（自动排队）。

用法（在项目文件夹里跑，只用系统自带的 python）：
  python3 -I tools/site/places/prts.py find 词 [词…]      # 在 PRTS 里搜，列出页名和含这个词的一小段（它的中文搜索很弱，搜不到不等于没有；先搜本机的）
  python3 -I tools/site/places/prts.py list 前缀          # 列出以这个前缀开头的页名
  python3 -I tools/site/places/prts.py get 页名 [页名…]   # 取原文，存到 research/buildings/raw/；research/raw/ 里已有的不再取

取回来的文件名和 research/raw/ 一样：页名里的 / 换成 __，: 换成 _。
遇到 403、验证码、或返回的不是数据，立刻停下，退出码 3；不要重试、不要绕。
"""
import contextlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time

PROJECT = pathlib.Path(__file__).resolve().parents[3]
OUT = PROJECT / 'research/buildings/raw'
LOCAL = PROJECT / 'research/raw'
QUEUE = PROJECT / 'docs/建筑档案/_PRTS排队'
AGENT = 'terra-map-research/0.2 (automated script; non-commercial fan project)'
SLOTS, GAP, STALE = 3, 1.5, 600


@contextlib.contextmanager
def slot():
    """占一个号；都占着就等。占号的程序死掉超过十分钟，它的号作废"""
    QUEUE.mkdir(parents=True, exist_ok=True)
    mine, waited = None, 0
    while mine is None:
        for i in range(1, SLOTS + 1):
            path = QUEUE / f'号{i}'
            try:
                path.mkdir()
                mine = path
                break
            except FileExistsError:
                with contextlib.suppress(FileNotFoundError):
                    if time.time() - path.stat().st_mtime > STALE:
                        path.rename(QUEUE / f'作废_{i}_{int(time.time())}')
        if mine is None:
            if waited % 60 == 0:
                print(f'排队中，已等 {waited} 秒', file=sys.stderr)
            time.sleep(3)
            waited += 3
    try:
        yield mine
    finally:
        shutil.rmtree(mine, ignore_errors=True)


def ask(mine, **query):
    os.utime(mine)
    command = ['curl', '-sS', '-m', '40', '-A', AGENT, '-w', '\n%{http_code}', '-G', 'https://prts.wiki/api.php']
    for key, value in {'format': 'json', 'formatversion': '2', **query}.items():
        command += ['--data-urlencode', f'{key}={value}']
    reply = subprocess.run(command, capture_output=True, text=True)
    time.sleep(GAP)
    body, _, code = reply.stdout.rpartition('\n')
    try:
        assert code == '200'
        return json.loads(body)
    except (AssertionError, ValueError):
        print(f'停：PRTS 返回 {code}，{(body or reply.stderr)[:160]!r}。不要重试，写进报告。', file=sys.stderr)
        raise SystemExit(3) from None


def name_of(title):
    return title.replace('/', '__').replace(':', '_') + '.wiki'


def get(mine, title):
    name = name_of(title)
    for folder in (LOCAL, OUT):
        for hit in folder.rglob('*.wiki'):
            if hit.name == name:
                return f'已有 {hit.relative_to(PROJECT)}'
    reply = ask(mine, action='parse', page=title, prop='wikitext', redirects=1)
    if 'error' in reply:
        return f"没有这一页（{reply['error'].get('code')}）"
    text = reply['parse']['wikitext']
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(f'<!-- https://prts.wiki/w/{title} 取于 {time.strftime("%Y-%m-%d")} -->\n{text}')
    return f'取到 research/buildings/raw/{name}，{len(text)} 字'


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ('find', 'list', 'get'):
        raise SystemExit(__doc__)
    what, words = sys.argv[1], sys.argv[2:]
    with slot() as mine:
        for word in words:
            if what == 'get':
                print(word, '：', get(mine, word), sep='')
            elif what == 'list':
                reply = ask(mine, action='query', list='allpages', apprefix=word, aplimit=300)
                print(*[p['title'] for p in reply['query']['allpages']], sep='\n')
            else:
                reply = ask(mine, action='query', list='search', srsearch=word, srnamespace='0|3000', srlimit=40, srprop='snippet')
                print(f"# {word}：{len(reply['query']['search'])} 页")
                for hit in reply['query']['search']:
                    print(hit['title'], '|', re.sub(r'<[^>]+>|\s+', '', hit['snippet'])[:90])


main()
