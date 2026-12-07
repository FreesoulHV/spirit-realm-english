import sys, os, re, collections
sys.path.insert(0, os.path.dirname(__file__))
from locres import read_locres, read_locmeta
base = sys.argv[1]
print('locmeta:', read_locmeta(os.path.join(base, 'Game.locmeta')))
files = {c: read_locres(os.path.join(base, c, 'Game.locres')) for c in ('en', 'en-US', 'zh-Hant')}
flat = {}
han = re.compile(r'[\u4e00-\u9fff]')
for c, (ver, d) in files.items():
    f = {(ns, k): v for ns, ks in d.items() for k, v in ks.items()}
    flat[c] = f
    texts = [t for _, t in f.values()]
    print(f'{c:8} v{ver}  namespaces={len(d):4}  entrées={len(f):6}  avec idéogrammes={sum(bool(han.search(t)) for t in texts):6}  vides={sum(not t.strip() for t in texts)}')
    top = collections.Counter(ns for ns, _ in f).most_common(6)
    print('          namespaces principaux:', top)
en, us, ht = flat['en'], flat['en-US'], flat['zh-Hant']
print('clés en ∩ en-US:', len(en.keys() & us.keys()), '| en seul:', len(en.keys() - us.keys()), '| en-US seul:', len(us.keys() - en.keys()))
print('clés en ∩ zh-Hant:', len(en.keys() & ht.keys()))
diff = [k for k in en.keys() & us.keys() if en[k][1] != us[k][1]]
print('clés communes où en != en-US:', len(diff))
print('--- échantillon en / en-US / zh-Hant')
import random; random.seed(7)
for k in random.sample(sorted(en.keys() & us.keys() & ht.keys()), 12):
    print(repr(k[1])[:40])
    print('   en   :', en[k][1][:110].replace('\n', ' / '))
    print('   en-US:', us[k][1][:110].replace('\n', ' / '))
    print('   zhHant:', ht[k][1][:110].replace('\n', ' / '))
