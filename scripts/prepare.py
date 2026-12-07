"""Déduplique les textes chinois et découpe en lots de traduction.

data/unique.json  : [{id, zh, en_jeu, n, ns}] un par texte chinois distinct
data/keys.json    : {"ns|clé": id}
lots/<nom>_NN.json: lots à traduire
"""
import sys, os, re, json, hashlib, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from locres import read_locres
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(root, 'extract', 'pak0', 'X_Game', 'Content', 'Localization', 'Game')
zh = read_locres(os.path.join(src, 'en', 'Game.locres')).as_dict()
en = read_locres(os.path.join(src, 'en-US', 'Game.locres')).as_dict()
han = re.compile(r'[\u4e00-\u9fff]')
by_text = collections.defaultdict(list)
for k, t in zh.items(): by_text[t].append(k)
unique, keys = [], {}
for t, ks in by_text.items():
    i = hashlib.sha1(t.encode('utf-8')).hexdigest()[:10]
    ens = collections.Counter(en.get(k, '') for k in ks).most_common(1)[0][0]
    unique.append({'id': i, 'zh': t, 'en_jeu': ens, 'n': len(han.findall(t)), 'ns': sorted({k[0] for k in ks})[0] or 'ui'})
    for k in ks: keys[f'{k[0]}|{k[1]}'] = i
os.makedirs(os.path.join(root, 'data'), exist_ok=True)
json.dump(unique, open(os.path.join(root, 'data', 'unique.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(keys, open(os.path.join(root, 'data', 'keys.json'), 'w', encoding='utf-8'), ensure_ascii=False)
name, lo, hi, parts = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
sel = sorted((u for u in unique if lo <= u['n'] <= hi), key=lambda u: (u['ns'], u['zh']))
os.makedirs(os.path.join(root, 'lots'), exist_ok=True)
size = -(-len(sel) // parts)
for p in range(parts):
    chunk = [{k: u[k] for k in ('id', 'zh', 'en_jeu', 'ns')} for u in sel[p * size:(p + 1) * size]]
    json.dump(chunk, open(os.path.join(root, 'lots', f'{name}_{p + 1:02}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(f'{name}_{p + 1:02}.json : {len(chunk)} textes, {sum(len(c["zh"]) for c in chunk)} caractères')
