"""Contrôle un lot traduit : python -I -X utf8 scripts/valider.py court_01
Lit lots/<lot>.json et traductions/<lot>.json ({id: anglais}). Code retour 1 si un défaut bloquant."""
import sys, os, re, json, collections
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
lot = sys.argv[1]
src = json.load(open(os.path.join(root, 'lots', lot + '.json'), encoding='utf-8'))
out_path = os.path.join(root, 'traductions', lot + '.json')
tr = json.load(open(out_path, encoding='utf-8'))
han = re.compile(r'[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]')
tag = re.compile(r'\{[^}]*\}|<[^>]*>|\n')
errs, warns = [], []
ids = {u['id'] for u in src}
for u in src:
    t = tr.get(u['id'])
    if t is None: errs.append(f"{u['id']} manquant : {u['zh']}"); continue
    if not isinstance(t, str) or not t.strip(): errs.append(f"{u['id']} vide : {u['zh']}"); continue
    if han.search(tag.sub('', t)): errs.append(f"{u['id']} idéogramme ou ponctuation chinoise restant : {t!r}")
    # des espaces en série (3 et plus) servent de saut de ligne dans certains textes d'assets
    zh_norm = re.sub(r' {3,}', '\n', u['zh']).replace('\r\n', '\n'); t_norm = t.replace('\r\n', '\n')
    # <主角名> n'est pas une vraie variable (affiché tel quel) : on peut le retirer de la traduction
    zh_c, t_c = u['zh'].replace('<主角名>', ''), t.replace('<主角名>', '')
    zh_norm, t_norm = zh_norm.replace('<主角名>', ''), t_norm.replace('<主角名>', '')
    C = collections.Counter
    if C(tag.findall(zh_c)) != C(tag.findall(t_c)) and C(tag.findall(zh_norm)) != C(tag.findall(t_norm)):
        errs.append(f"{u['id']} balises différentes : {u['zh']!r} -> {t!r}")
    n = len(re.findall(r'[\u4e00-\u9fff]', u['zh']))
    if 1 <= n <= 4 and len(t) > 24: warns.append(f"{u['id']} long ({len(t)}) : {u['zh']} -> {t}")
extra = set(tr) - ids
if extra: errs.append(f'{len(extra)} id inconnus, ex. {sorted(extra)[:3]}')
print(f'{lot} : {len(tr)}/{len(src)} traduits, {len(errs)} défauts, {len(warns)} trop longs')
for e in errs[:40]: print('  DÉFAUT', e)
for w in warns[:20]: print('  long  ', w)
sys.exit(1 if errs else 0)
