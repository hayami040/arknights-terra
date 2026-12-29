"""记下 common/ 和炎国原件每个文件的指纹（md5）。check 会拿它核对有没有人改过。只有维护 common 的人在改完、重跑过炎国回归以后才跑它"""
import hashlib, json, pathlib
C = pathlib.Path(__file__).resolve().parent; N = C.parent; F = sorted(p for p in [*C.iterdir(), *N.iterdir()] if p.is_file() and p.suffix in ('.py', '.sh', '.json', '.md') and p.name != '指纹.json'); J = {str(p.relative_to(N)): hashlib.md5(p.read_bytes()).hexdigest() for p in F}; (C / '指纹.json').write_text(json.dumps(J, ensure_ascii=False, indent=1)); print('记下', len(J), '个文件')
