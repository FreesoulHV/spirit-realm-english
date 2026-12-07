"""Repère les traductions probablement rangées sous le mauvais texte.
Signaux : chiffres différents du chinois, longueur invraisemblable, aucun mot commun avec l'anglais du jeu."""
import sys, os, re, json, glob
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
uniq = {u['id']: u for u in json.load(open(os.path.join(root, 'data', 'unique.json'), encoding='utf-8'))}
STOP = set('the a an of to and in is are was be for on with as by at it this that you your i me my we our he she his her they them not no from or but have has had will would can could do does did so if then there their what who which all any some one'.split())
def words(t): return {w for w in re.findall(r'[a-z]{3,}', t.lower()) if w not in STOP}
def digits(t): return sorted(re.findall(r'\d+', re.sub(r'\{[^}]*\}', '', t)))
lots = sys.argv[1:] or [os.path.basename(f)[:-5] for f in glob.glob(os.path.join(root, 'traductions', 'long_*.json'))]
total = 0
for lot in sorted(lots):
    tr = json.load(open(os.path.join(root, 'traductions', lot + '.json'), encoding='utf-8'))
    sus = []
    for i, t in tr.items():
        u = uniq[i]; zh, ej = u['zh'], u['en_jeu']; why = []
        if digits(zh) != digits(t): why.append('chiffres')
        r = len(t) / max(len(zh), 1)
        if r < 0.8 or r > 9: why.append(f'ratio {r:.1f}')
        wj, wt = words(ej), words(t)
        if len(wj) >= 4 and len(wt) >= 4 and not (wj & wt): why.append('aucun mot commun')
        if len(why) >= 2 or 'aucun mot commun' in why: sus.append((i, why, zh, t))
    total += len(sus)
    print(f'{lot} : {len(tr)} entrées, {len(sus)} suspectes')
    for i, why, zh, t in sus[:6]: print(f'   {i} {why} | {zh[:30]!r} -> {t[:60]!r}')
print('total suspectes :', total)
