"""Phase 4 : génère les tables Lua du mod UE4SS SpiritRealmEN (traduction à l'affichage).

python -X utf8 scripts/build_ue4ss.py   (pypinyin installé dans tools/pylib)
  mod/SpiritRealmEN/scripts/dict.lua    : chinois -> anglais (toutes nos traductions + compléments)
  mod/SpiritRealmEN/scripts/pinyin.lua  : idéogramme -> syllabe, noms de famille (simples et doubles)
"""
import os, sys, json, glob, re
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(root, 'tools', 'pylib'))
from pypinyin import lazy_pinyin, Style

out = os.path.join(root, 'mod', 'SpiritRealmEN', 'scripts'); os.makedirs(out, exist_ok=True)

def lua_str(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\r', '\\r').replace('\n', '\\n') + '"'

# 1. dictionnaire : zh (source exacte) -> en, toutes les traductions validées ; zz_corrections en dernier
sys.path.insert(0, os.path.join(root, 'scripts'))
from index_zh import zh_par_id
zh_by_id = zh_par_id()        # chinois relu dans la copie locale du jeu (rien de versionné)
d = {}
for f in sorted(glob.glob(os.path.join(root, 'traductions', '*.json'))):
    for i, en in json.load(open(f, encoding='utf-8')).items():
        if i in zh_by_id: d[zh_by_id[i]] = en
d.update(json.load(open(os.path.join(root, 'data', 'traductions_bytecode.json'), encoding='utf-8')))
# anglais officiel pour ce que nous n'avons pas traduit (le pak l'affiche déjà) : sans lui, un texte composé
# à l'exécution retombe en pinyin. Les entrées officielles cassées (variables perdues) sont écartées.
from locres import read_locres
_loc = os.path.join(root, 'extract', 'pak0', 'X_Game', 'Content', 'Localization', 'Game')
_us = read_locres(os.path.join(_loc, 'en-US', 'Game.locres')).as_dict()
_args = lambda s: sorted(re.findall(r'\{[^{}]*\}', s))
for k, z in read_locres(os.path.join(_loc, 'en', 'Game.locres')).as_dict().items():
    e = _us.get(k)
    if e and z not in d and 'NO NAME SPACE' not in e and _args(e) == _args(z): d[z] = e
extra = os.path.join(root, 'data', 'affichage_complements.json')   # textes vus en jeu, hors de nos lots
if os.path.exists(extra):                                           # complète, ne remplace jamais une traduction
    for k, v in json.load(open(extra, encoding='utf-8')).items(): d.setdefault(k, v)
def fnv1a64(s):
    """Empreinte FNV-1a 64 bits, signée comme un entier Lua 5.4. Le dictionnaire publié ne contient aucun
    texte du jeu, seulement ces empreintes ; main.lua calcule la même sur le texte affiché."""
    h = 0xcbf29ce484222325
    for b in s.encode('utf-8'):
        h = ((h ^ b) * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF
    return h - (1 << 64) if h >= (1 << 63) else h


keys = {}
for zh in d:
    k = fnv1a64(zh)
    if k in keys and keys[k] != zh: sys.exit(f'collision FNV : {zh!r} / {keys[k]!r}')
    keys[k] = zh
with open(os.path.join(out, 'dict.lua'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('-- généré par scripts/build_ue4ss.py : empreinte FNV-1a 64 du texte chinois -> anglais\nreturn {\n')
    for k, zh in sorted(keys.items()):
        f.write(f'[{k}]={lua_str(d[zh])},\n')
    f.write('}\n')

# 2. pinyin : chaque idéogramme courant (GB2312) + vocabulaire du jeu ; lecture de nom de famille à part
chars = set()
for zh in d: chars.update(c for c in zh if '\u4e00' <= c <= '\u9fff')
for code in range(0x4e00, 0xa000):
    c = chr(code)
    try: c.encode('gb2312'); chars.add(c)
    except UnicodeEncodeError: pass
noms_path = os.path.join(root, 'data', 'noms_exe.json')
if not os.path.exists(noms_path):
    # listes du générateur de noms, codées en UTF-16 dans l'exécutable (noms de famille puis prénoms)
    from jeu import WIN64
    b = open(os.path.join(WIN64, 'X_Game-Win64-Shipping.exe'), 'rb').read()
    i = b.find('慕容'.encode('utf-16-le'))
    ok = lambda p: (lambda c: c == 0 or 0x4e00 <= c <= 0x9fff)(int.from_bytes(b[p:p + 2], 'little'))
    lo, hi = i, i
    while ok(lo - 2): lo -= 2
    while ok(hi): hi += 2
    json.dump({'noms_famille': [w for w in b[lo:hi].decode('utf-16-le').split('\0') if w]},
              open(noms_path, 'w', encoding='utf-8'), ensure_ascii=False)
noms = json.load(open(noms_path, encoding='utf-8'))['noms_famille']
fin = noms.index('辗迟') + 1                       # la liste des noms de famille s'arrête là, les prénoms suivent
surnames = noms[:fin] + ['夜']   # 夜 : nom de famille de PNJ d'histoire (夜沉舟), absent de la liste du jeu
chars.update(c for s in noms for c in s)
SURNAME_READING = {'夜': 'ye', '单': 'shan', '仇': 'qiu', '解': 'xie', '曾': 'zeng', '区': 'ou', '朴': 'piao', '查': 'zha',
                   '盖': 'ge', '尉迟': 'yuchi', '万俟': 'moqi', '乐': 'yue', '翟': 'zhai', '缪': 'miao', '覃': 'qin',
                   '召': 'shao', '长孙': 'zhangsun', '澹台': 'tantai', '令狐': 'linghu', '仉': 'zhang', '眭': 'sui'}
with open(os.path.join(out, 'pinyin.lua'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('-- généré par scripts/build_ue4ss.py : ne pas éditer\nlocal P = {}\nP.char = {\n')
    for c in sorted(chars):
        f.write(f'[{lua_str(c)}]="{lazy_pinyin(c, style=Style.NORMAL)[0]}",\n')
    f.write('}\nP.surname = {\n')
    for s in surnames:
        r = SURNAME_READING.get(s) or ''.join(SURNAME_READING.get(c) or lazy_pinyin(c)[0] for c in s)
        f.write(f'[{lua_str(s)}]="{r}",\n')
    f.write('}\nreturn P\n')
print(f'dictionnaire {len(d)} entrées | pinyin {len(chars)} caractères | noms de famille {len(surnames)}')
