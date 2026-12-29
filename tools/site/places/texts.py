"""读介绍：research/buildings/介绍/<国>.txt。写法：
  == 代号
  一行：它是什么
  正文，空一行分段；每句后面 [3,5] 是依据哪几条事实（research/buildings/<国>.json 里那座建筑的第几条，从 1 数），
  [无] 是说“官方没有写过”，没有摘录可引。
"""
import re


def read(path):
    """→ {代号: {'what', 'text': [段], 'claims': [(句子, [编号])]}}"""
    places = {}
    for block in re.split(r'^== *', path.read_text(), flags=re.M)[1:]:
        code, what, body = block.split('\n', 2)
        paragraphs, claims = [], []
        for paragraph in re.split(r'\n\s*\n', body.strip()):
            pieces = re.findall(r'(.*?)\[([\d,无]+)\]\s*', paragraph, flags=re.S)
            rest = re.sub(r'.*?\[[\d,无]+\]\s*', '', paragraph, flags=re.S)
            if rest.strip():
                pieces.append((rest, ''))                       # 没标依据的尾巴，核对时会报
            paragraphs.append(''.join(words.strip() for words, _ in pieces))
            claims += [(words.strip(), None if refs == '无' else [int(n) for n in refs.split(',') if n]) for words, refs in pieces]
        places[code.strip()] = {'what': what.strip(), 'text': paragraphs, 'claims': claims}
    return places
