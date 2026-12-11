"""Phase 3 : du scan brut aux textes qu'on peut traduire sans risque.

python -I -X utf8 scripts/selection.py
  entrée  : data/scan/all.json (scan_assets.py)
  sorties : data/scan/plausibles.json (vrai texte chinois), data/scan/surs.json (textes sûrs)

Plausible : au moins 95 % des idéogrammes appartiennent au vocabulaire du jeu (locres) ; le reste est
  du CJK, de la ponctuation pleine chasse ou de l'ASCII imprimable. Filtre les octets pris pour du texte.
Sûr : n'apparaît QUE dans des tables de données ou des écrans (.uexp, FString/FText), jamais dans le
  bytecode ni une table de noms (ce serait un identifiant que le code compare : y toucher casse le jeu).
  Au moins 2 caractères : un caractère isolé est presque toujours un faux positif (crash du 07/12).
"""
import os, sys, re, json, collections
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(root, 'scripts'))
from locres import read_locres

srcs = set(read_locres(os.path.join(root, 'extract', 'pak0', 'X_Game', 'Content', 'Localization', 'Game', 'en', 'Game.locres')).as_dict().values())
vocab = set(c for t in srcs for c in t)
HAN = re.compile(r'[一-鿿]')
OK_CHAR = re.compile(r'[一-鿿　-〿＀-￯—…“”‘’· -~\r\n\t]')
IDENT = re.compile(r'_|/|[A-Za-z]\w*\.[A-Za-z]|^Engine\.|\?|@')
BADPFX = re.compile(r'^(?!SM_Dialog)(NS|M|MI|MF|SM|SK|SKM|T|P|A|ABP|AM|BS|PHYS|SKEL|MAT|Mat|FX)_')


def courant(c):
    try: c.encode('gb2312'); return True
    except UnicodeEncodeError: return False


def plausible(t):
    # chaque idéogramme dans le jeu de caractères courant GB2312 (des octets quelconques y tombent rarement),
    # et au moins la moitié dans le vocabulaire du jeu ; 95 % excluait des noms courts à un caractère rare (07/12)
    h = HAN.findall(t)
    if not h or not all(c in vocab or courant(c) for c in h): return False
    if sum(c in vocab for c in h) / len(h) < 0.3: return False
    return all(OK_CHAR.match(c) for c in t)


def data_ctx(x):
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


allr = json.load(open(os.path.join(root, 'data', 'scan', 'all.json'), encoding='utf-8'))
pl = [x for x in allr if plausible(x['text'])]
json.dump(pl, open(os.path.join(root, 'data', 'scan', 'plausibles.json'), 'w', encoding='utf-8'), ensure_ascii=False)
occ = collections.defaultdict(list)
for x in pl: occ[x['text']].append(x)
# Noms de nœuds/états (graphes de dialogue) : ils apparaissent aussi en morceau d'identifiant
# (« TEMPLATE_SM_Dialog_X_C_任务已完成_1_... »). Un nom de nœud peut servir à la logique : on n'y touche pas.
noeuds = set()
for x in allr:
    if '_' in x['text']:
        noeuds.update(p for p in x['text'].split('_') if HAN.search(p))
safe, why = [], collections.Counter()
for t, xs in occ.items():
    if len(t) < 2 or IDENT.search(t) or re.search(r'\d{2,}$', t): continue
    if t in noeuds: why['nom de nœud'] += 1; continue
    data = [x for x in xs if data_ctx(x) and not BADPFX.match(x['file'].rsplit('/', 1)[-1])]
    if not data: continue
    if len(data) != len(xs): why['référencé ailleurs'] += 1; continue
    safe.append({'zh': t, 'n': len(data), 'files': sorted({x['file'].split('Content/')[1] for x in data})})
json.dump(safe, open(os.path.join(root, 'data', 'scan', 'surs.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(f'plausibles {len(pl)} | sûrs {len(safe)} ({sum(s["n"] for s in safe)} occurrences) | écartés {dict(why)}')

# Dialogues : FText à clé dans le bytecode des SM_Dialog, absentes du locres -> ajoutées au locres (sans patch binaire)
loc = read_locres(os.path.join(root, 'extract', 'pak0', 'X_Game', 'Content', 'Localization', 'Game', 'en', 'Game.locres')).as_dict()
cles = {}
for x in allr:
    if x['form'] == 'bytecode' and os.path.basename(x['file']).startswith('SM_Dialog') and plausible(x['text']):
        k = (x.get('ns') or '', x['key'])
        if k not in loc: cles[k[0] + '|' + k[1]] = x['text']
json.dump(cles, open(os.path.join(root, 'data', 'scan', 'dialogue_cles.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(f'dialogues à clé absentes du locres : {len(cles)} ({len(set(cles.values()))} textes distincts)')

# Autres FText à clé jamais exportées (écrans, objets, compétences : ex. la lance de départ, « {Distance} 丈 »)
# -> ajoutées au locres comme les dialogues. Écartées si le même texte existe ailleurs sous une forme qui
# peut servir d'identifiant (chaîne de bytecode, table de noms .uasset).
HEX = re.compile(r'^[0-9A-F]{32}$')
loc_obj = read_locres(os.path.join(root, 'extract', 'pak0', 'X_Game', 'Content', 'Localization', 'Game', 'en', 'Game.locres'))
nss = {ns for _, ns, _ in loc_obj.namespaces}
occ_all = collections.defaultdict(list)
for x in allr: occ_all[x['text']].append(x)
ui, prudence = {}, 0
for x in allr:
    if not (x['form'] in ('ftext', 'bytecode') and x.get('ns') in nss and HEX.match(x.get('key') or '') and plausible(x['text'])): continue
    k = x['ns'] + '|' + x['key']
    if (x['ns'], x['key']) in loc or k in cles: continue
    if any(y['form'] == 'bytecode_str' or y['file'].endswith('.uasset') for y in occ_all[x['text']]): prudence += 1; continue
    ui[k] = x['text']
json.dump(ui, open(os.path.join(root, 'data', 'scan', 'cles_ui.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(f'autres textes à clé absents du locres : {len(ui)} (écartés par prudence : {prudence})')
