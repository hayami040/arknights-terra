#!/usr/bin/env python3
"""看一份定稿改了什么：原来 → 现在。用法：python3 -I tools/fix_diff.py bolivar-1 [更多]"""
import json, sys
S = '_tmp/recheck/tasks/'
for c in sys.argv[1:]:
    d = json.load(open(f'fixes/{c}.json'))
    if 'people' in d:
        o = {x['name']: x['现稿'] for x in json.load(open(S + c + '_题.json'))}
        for p in d['people']:
            q = o[p['name']]; print(p['name'], '|', q['place'], '→', p['place'], '|', q['branch'], '→', p['branch'], '|', q['why'], '→', p['why'], '|', p.get('note', ''), '|', p.get('change', ''))
        continue
    o = {x['id']: x for x in json.load(open(S + c + '_现稿.json'))}
    for t in d['ties']:
        q = o[t['id']]; same = q['summary'] == t.get('summary') and q['strength'] == t.get('strength')
        if not same: print(t['id'], t['action'], f"{t['a']}–{t['b']}", f"{q['strength']}→{t.get('strength')}", '|', q['summary'], '→', t.get('summary', t.get('why')), '|', t.get('status', ''), t.get('note', ''))
