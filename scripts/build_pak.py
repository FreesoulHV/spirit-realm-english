"""Construit le mod de traduction : un trio pakchunk99-Windows_P.{pak,utoc,ucas}.

Le réglage « Simplified Chinese » du jeu lit la culture native `en` (texte chinois d'origine).
On y place l'anglais : le jeu reste dans son mode chinois, celui que ses développeurs testent.

Source de l'anglais : `--source jeu` = traduction en-US livrée par le jeu (v0),
                      sinon un fichier JSON {"<ns>|<clé>": "texte"} qui la complète.
"""
import argparse, json, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from locres import read_locres, write_locres

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument('--traduction', help='JSON {"ns|clé": texte} prioritaire sur l\'anglais du jeu')
ap.add_argument('--zen', default=os.path.join(root, 'build', 'zen'), help='dossier du .utoc/.ucas (assets modifiés)')
ap.add_argument('--installer', action='store_true', help='copie le trio dans le dossier Paks du jeu')
args = ap.parse_args()

src = os.path.join(root, 'extract', 'pak0', 'X_Game', 'Content', 'Localization', 'Game')
english = read_locres(os.path.join(src, 'en-US', 'Game.locres')).as_dict()
ours = {}
if args.traduction:
    ours = {tuple(k.split('|', 1)): v for k, v in json.load(open(args.traduction, encoding='utf-8')).items()}

stage = os.path.join(root, 'build', 'stage')
shutil.rmtree(stage, ignore_errors=True)
loc = read_locres(os.path.join(src, 'en', 'Game.locres'))
stats = {'nous': 0, 'jeu': 0, 'chinois': 0}
def pick(k, t):
    if k in ours: stats['nous'] += 1; return ours[k]
    if k in english: stats['jeu'] += 1; return english[k]
    stats['chinois'] += 1; return t
loc.map_texts(pick)
# garde-fou : une variable de format ({0}, {Value}…) perdue dans l'anglais affiche « 0 » ou un texte figé
# (bonus de méridiens à 0, « NO NAME SPACE NO KEY VALUE!! » de l'anglais officiel, 08/12)
import re
_args = lambda s: sorted(re.findall(r'\{[^{}]*\}', s))
native = read_locres(os.path.join(src, 'en', 'Game.locres')).as_dict()
perdus = [k[1] for k, t in loc.items() if k in native and _args(native[k]) != _args(t)]
if perdus: print(f'ATTENTION variables de format différentes du chinois : {len(perdus)}', perdus[:10])

# Clés absentes du locres d'origine (dialogues d'histoire : FText à clé jamais exportées par les développeurs).
# Le jeu cherche le texte par (espace de noms, clé) puis vérifie le hachage du texte source : on les ajoute.
import hashlib
from uehash import key_hash, source_hash
extra_path = os.path.join(root, 'data', 'scan', 'dialogue_cles.json')
if args.traduction and os.path.exists(extra_path):
    by_id = {}
    import glob
    for f in sorted(glob.glob(os.path.join(root, 'traductions', '*.json'))):
        by_id.update(json.load(open(f, encoding='utf-8')))
    present = loc.as_dict()
    nsmap = {ns: i for i, (_, ns, _) in enumerate(loc.namespaces)}
    added = 0
    extra = json.load(open(extra_path, encoding='utf-8'))
    ui_path = os.path.join(root, 'data', 'scan', 'cles_ui.json')
    if os.path.exists(ui_path): extra.update(json.load(open(ui_path, encoding='utf-8')))
    for k, zh in extra.items():
        ns, key = k.split('|', 1)
        en = by_id.get(hashlib.sha1(zh.encode('utf-8')).hexdigest()[:10])
        if en is None or (ns, key) in present: continue
        if ns not in nsmap:
            loc.namespaces.append((key_hash(ns), ns, [])); nsmap[ns] = len(loc.namespaces) - 1
        loc.namespaces[nsmap[ns]][2].append((key_hash(key), key, source_hash(zh), en)); added += 1
    stats['ajoutées'] = added
out = os.path.join(stage, 'X_Game', 'Content', 'Localization', 'Game', 'en')
os.makedirs(out, exist_ok=True)
write_locres(loc, os.path.join(out, 'Game.locres'))

dist = os.path.join(root, 'build', 'dist'); os.makedirs(dist, exist_ok=True)
name = 'SpiritRealmEN_P'
subprocess.run([os.path.join(root, 'tools', 'repak', 'repak.exe'), 'pack', '-q', '--version', 'V11',
                '-m', '../../../', stage, os.path.join(dist, name + '.pak')], check=True)
for ext in ('.utoc', '.ucas'):  # conteneur IoStore vide : sans lui, UE 5.7 ignore le .pak
    shutil.copy(os.path.join(args.zen, name + ext), dist)
print('textes :', stats)
if args.installer:
    from jeu import PAKS
    paks = os.path.join(PAKS, 'AssetMods'); os.makedirs(paks, exist_ok=True)
    for ext in ('.pak', '.utoc', '.ucas'):
        shutil.copy(os.path.join(dist, name + ext), paks)
    print('installé dans', paks)
