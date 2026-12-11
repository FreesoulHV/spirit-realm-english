"""Phase 3 : traduit les chaînes chinoises des assets (tables de données, écrans) et les reconditionne.

python -I -X utf8 scripts/build_assets.py
  1. lit data/scan/plausibles.json (offsets) et data/scan/surs.json (textes sans risque)
  2. traduction = traductions/*.json par id (sha1 du chinois), zz_corrections en dernier
  3. patche chaque package legacy dans build/zen_stage, puis retoc to-zen -> build/zen_assets
Ensuite : build_pak.py --zen build/zen_assets
"""
import os, sys, json, glob, hashlib, shutil, struct, subprocess, collections
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(root, 'scripts'))
from patch_asset import patch_package

def sid(zh): return hashlib.sha1(zh.encode('utf-8')).hexdigest()[:10]

by_id = {}
for f in sorted(glob.glob(os.path.join(root, 'traductions', '*.json'))):
    by_id.update(json.load(open(f, encoding='utf-8')))
safe = {s['zh'] for s in json.load(open(os.path.join(root, 'data', 'scan', 'surs.json'), encoding='utf-8'))}
occ = json.load(open(os.path.join(root, 'data', 'scan', 'plausibles.json'), encoding='utf-8'))

def data_occ(x):
    n = x['file'].rsplit('/', 1)[-1]
    table = n.startswith('DT_') or 'QuestInfo' in n or '/Tables/' in x['file']
    # blueprints d'objets : descriptions seulement (ponctuation de phrase). Un nom d'objet court peut servir
    # d'identifiant (inventaire sauvegardé) : il reste chinois dans les données et se traduit à l'affichage (08/12)
    item_desc = '/Blueprints/Items/' in x['file'] and any(c in x['text'] for c in '，。！？；：')
    # plans d'arrangement et de talisman (boutique, infobulle) : la sauvegarde stocke l'objet par chemin
    # (ZFBP_Item…, Runes_Blueprint…), jamais par ce nom affiché, relu dans Freesoul.sav (08/12)
    # forge plans and pill recipes: nom et description, jamais stockés dans la sauvegarde. Les noms de
    # matériaux et d'équipement, eux, y sont écrits en clair : ils restent chinois dans les données (08/12)
    plan = (n.startswith(('ZFBP_Item', 'Runes_Blueprint', 'Runes_BP_')) and '设计图' in x['text']) or n.startswith(('CraftBlueprint_', 'ElixirBlueprint_'))
    return x['file'].endswith('.uexp') and x['form'] in ('fstring', 'ftext') and (table or item_desc or plan or n.startswith(('WBP_', 'SM_Dialog', 'QuestItem_', 'GFGAS_Item_', 'GF_CuiLianFa_', 'ZFDA_', 'ZF_item_')))

edits = collections.defaultdict(dict); missing = set()
_ex = os.path.join(root, 'data', 'paquets_exclus.json')
exclus = set(json.load(open(_ex, encoding='utf-8'))['paquets']) if os.path.exists(_ex) else set()
for x in occ:
    if x['text'] not in safe or not data_occ(x): continue
    if x['file'].rsplit('/', 1)[-1][:-5] in exclus: continue
    # un seul caractère = presque toujours des octets quelconques pris pour une chaîne (crash WBP_PlayerAttributes, 07/12)
    if len(x['text']) < 2: continue
    en = by_id.get(sid(x['text']))
    if en is None: missing.add(x['text']); continue
    edits[x['file']][x['off']] = (x['text'], en)

# exceptions d'un seul caractère, vérifiées à la main (patch_package refuse si le texte attendu n'est plus là)
unit = json.load(open(os.path.join(root, 'data', 'patchs_unitaires.json'), encoding='utf-8'))
for rel, lst in unit.items():
    if rel.startswith('_'): continue
    for off, zh, en in lst: edits[rel][off] = (zh, en)
print(f'exceptions unitaires : {sum(len(v) for k, v in unit.items() if not k.startswith("_"))}')

# messages du bytecode (phrases ponctuées, seulement dans le bytecode) : remplacement à taille égale
bc = json.load(open(os.path.join(root, 'data', 'traductions_bytecode.json'), encoding='utf-8'))
inplace = collections.defaultdict(dict)
for x in occ:
    if x['form'] == 'bytecode_str' and x['text'] in bc and x['file'].endswith('.uexp'):
        inplace[x['file']][x['off']] = (x['text'], bc[x['text']])
print(f'messages de bytecode : {sum(len(v) for v in inplace.values())} dans {len(inplace)} fichiers')

stage = os.path.join(root, 'build', 'zen_stage')
shutil.rmtree(stage, ignore_errors=True)
legacy = os.path.join(root, 'extract', 'legacy')
ok, fail = 0, []
for rel in sorted(set(edits) | set(inplace)):
    ed = edits.get(rel, {})
    base = os.path.join(legacy, rel[:-5]); dst = os.path.join(stage, rel[:-5])
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    try:
        patch_package(base + '.uasset', base + '.uexp', ed, dst + '.uasset', dst + '.uexp', inplace.get(rel)); ok += 1
    except Exception as e:
        fail.append((rel, str(e)))
        for ext in ('.uasset', '.uexp'):
            if os.path.exists(dst + ext): os.remove(dst + ext)
# tailles de police : un flottant remplacé sur place, dans des écrans qu'aucune traduction ne modifie
pol = json.load(open(os.path.join(root, 'data', 'polices.json'), encoding='utf-8'))
for rel, lst in pol.items():
    if rel.startswith('_'): continue
    base = os.path.join(legacy, rel[:-5]); dst = os.path.join(stage, rel[:-5])
    ue = bytearray(open(base + '.uexp', 'rb').read())
    if rel in edits or rel in inplace or any(struct.unpack_from('<f', ue, o)[0] != vieux for o, vieux, _ in lst):
        fail.append((rel, 'taille de police inattendue, ou fichier déjà modifié')); continue
    for o, _, neuf in lst: struct.pack_into('<f', ue, o, neuf)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy(base + '.uasset', dst + '.uasset'); open(dst + '.uexp', 'wb').write(ue); ok += 1
print(f'packages patchés : {ok}, échecs : {len(fail)}, chaînes : {sum(len(e) for r, e in edits.items() if r not in dict(fail))}, sans traduction : {len(missing)}')
for r, e in fail: print('  ÉCHEC', r, e)

out = os.path.join(root, 'build', 'zen_assets'); os.makedirs(out, exist_ok=True)
for ext in ('.utoc', '.ucas', '.pak'):
    p = os.path.join(out, 'SpiritRealmEN_P' + ext)
    if os.path.exists(p): os.remove(p)
r = subprocess.run([os.path.join(root, 'tools', 'retoc', 'retoc.exe'), 'to-zen', '--version', 'UE5_7', stage,
                    os.path.join(out, 'SpiritRealmEN_P.utoc')], capture_output=True, text=True)
print('retoc :', r.returncode, (r.stdout + r.stderr).strip()[-400:])
