import sys, os, re, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from locres import read_locres
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(root, 'extract', 'pak0', 'X_Game', 'Content', 'Localization', 'Game')
zh = read_locres(os.path.join(src, 'en', 'Game.locres')).as_dict()
en = read_locres(os.path.join(src, 'en-US', 'Game.locres')).as_dict()
han = re.compile(r'[\u4e00-\u9fff]')
def n(t): return len(han.findall(t))
# déduplication : combien de textes chinois distincts ?
uniq = collections.Counter(zh.values())
print('lignes', len(zh), '| textes chinois distincts', len(uniq), '| caractères chinois (distincts)', sum(n(t) for t in uniq))
b = collections.Counter()
for t in uniq:
    c = n(t); b['0' if c == 0 else '1-4' if c <= 4 else '5-8' if c <= 8 else '9-20' if c <= 20 else '21-60' if c <= 60 else '61+'] += 1
print('textes distincts par longueur (idéogrammes):', dict(sorted(b.items(), key=lambda x: ['0','1-4','5-8','9-20','21-60','61+'].index(x[0]))))
print('par namespace:', {ns: sum(1 for k in zh if k[0] == ns) for ns in sorted({k[0] for k in zh})})
# balises / variables
tags = collections.Counter(m for t in uniq for m in re.findall(r'\{[^}]*\}|<[^>]*>|%[sdf]|\n', t))
print('balises fréquentes:', tags.most_common(15))
# n-grammes fréquents pour le glossaire
ng = collections.Counter()
for t, c in uniq.items():
    s = ''.join(han.findall(t))
    for L in (2, 3, 4):
        for i in range(len(s) - L + 1): ng[s[i:i+L]] += 1
print('n-grammes fréquents:', [g for g, _ in ng.most_common(120)])
