import sys, os, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from locres import read_locres, write_locres
base, tmp = sys.argv[1], sys.argv[2]
for c in ('en', 'en-US', 'zh-Hant'):
    src = os.path.join(base, c, 'Game.locres'); dst = os.path.join(tmp, f'rt-{c}.locres')
    a = read_locres(src); write_locres(a, dst); b = read_locres(dst)
    same_bytes = open(src, 'rb').read() == open(dst, 'rb').read()
    print(f'{c:8} relu identique: {a.namespaces == b.namespaces}  octets identiques: {same_bytes}')
