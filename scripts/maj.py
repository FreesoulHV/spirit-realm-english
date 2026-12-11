"""Reconstruction du mod après une mise à jour du jeu : une commande par étape.

  python -X utf8 scripts/maj.py verifier            le jeu a-t-il changé depuis la dernière construction ?
  python -X utf8 scripts/maj.py preparer            jeu fermé : retire le mod, ré-extrait, re-scanne,
                                                    écrit lots/maj_<date>.json avec les SEULS textes nouveaux
  (traduire le lot, puis : python -I -X utf8 scripts/valider.py maj_<date>)
  python -X utf8 scripts/maj.py construire          valide tout, reconstruit pak + assets + tables UE4SS, installe
  python -X utf8 scripts/maj.py publier [visibilité]  copie le pak dans l'objet Workshop et affiche la commande SteamCMD
                                                    (visibilité : 2 privé par défaut, 0 public)

Pourquoi c'est obligatoire : le mod remplace ~400 fichiers du jeu par une copie patchée. Après une mise
à jour, ces copies sont périmées et passent par-dessus les nouvelles : texte faux, voire crash.
Règle : après une mise à jour, retirer SpiritRealmEN_P.* de Paks AVANT de jouer (preparer le fait).
"""
import os, sys, json, glob, re, shutil, stat, hashlib, subprocess, collections, datetime

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jeu import GAME, PAKS, WIN64   # chemin du jeu trouvé via Steam (ou SPIRIT_REALM_DIR)
ASSETMODS = os.path.join(PAKS, 'AssetMods')   # dossier où l'outil Workshop du jeu copie les mods « Asset »
WORKSHOP_ID = '3852359049'                     # objet Workshop « English Translation (Full Retranslation) »
V3_PROXY_SHA1 = '2f0795ed96e822242d056cdbca37a3a7a814527e'   # aaa.dll des développeurs, remis en dwmapi.dll par l'outil Workshop
EXE = os.path.join(WIN64, 'X_Game-Win64-Shipping.exe')
MOD = 'SpiritRealmEN_P'
LUA_DIR = 'SpiritRealmEN_ue4ss'               # dossier de notre mod Lua, à côté de ue4ss (déclaré dans UE4SS-settings.ini)
FP = os.path.join(root, 'data', 'empreinte_jeu.json')
PY = [sys.executable, '-X', 'utf8']
sid = lambda z: hashlib.sha1(z.encode('utf-8')).hexdigest()[:10]


def run(args, **kw):
    print('  >', ' '.join(os.path.basename(a) if i == 0 else a for i, a in enumerate(args))[:160], flush=True)
    r = subprocess.run(args, cwd=root, **kw)
    if r.returncode: sys.exit(f'échec ({r.returncode}) : {args}')


def jeu_ouvert():
    out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq X_Game-Win64-Shipping.exe'], capture_output=True).stdout
    return b'X_Game-Win64-Shipping' in out   # sortie en page de code OEM : comparer des octets


def empreinte():
    """Taille + date de chaque fichier du jeu qui compte (paks d'origine, exécutable)."""
    files = [p for p in glob.glob(os.path.join(PAKS, '*')) if os.path.isfile(p) and not os.path.basename(p).startswith(MOD)] + [EXE]
    return {os.path.basename(p): [os.path.getsize(p), int(os.path.getmtime(p))] for p in sorted(files)}


def verifier():
    if not os.path.exists(FP):
        print('aucune empreinte enregistrée : lancer « construire » une fois pour la créer'); return True
    old, new = json.load(open(FP, encoding='utf-8')), empreinte()
    diff = sorted(k for k in set(old) | set(new) if old.get(k) != new.get(k))
    if not os.path.exists(os.path.join(WIN64, 'dwmapi.dll')):
        print('dwmapi.dll absent (supprimé par le lanceur) : UE4SS ne se charge pas -> maj.py construire'); return True
    if not os.path.exists(os.path.join(WIN64, LUA_DIR, 'SpiritRealmEN', 'scripts', 'main.lua')):
        print('mod Lua absent (tooltips, affixes, méridiens non traduits) -> maj.py construire'); return True
    if diff:
        print('LE JEU A CHANGÉ :', ', '.join(diff))
        print('-> retirer le mod avant de jouer, puis : maj.py preparer'); return True
    print('jeu inchangé depuis la dernière construction : le mod installé est à jour'); return False


def preparer():
    if jeu_ouvert(): sys.exit('fermer le jeu d\'abord')
    # 1. retirer le mod installé (sécurité, et pour que l'extraction ne lise pas nos propres fichiers)
    for d in (PAKS, ASSETMODS):
        for ext in ('.pak', '.utoc', '.ucas'):
            p = os.path.join(d, MOD + ext)
            if os.path.exists(p): os.remove(p); print('retiré', os.path.relpath(p, PAKS))
    for p in glob.glob(os.path.join(ASSETMODS, 'Perso_*')): os.remove(p); print('retiré', os.path.basename(p))   # sinon extrait comme un fichier du jeu
    # 2. ré-extraire : textes du pak legacy (locres, ini) puis assets IoStore au format legacy
    shutil.rmtree(os.path.join(root, 'extract', 'pak0'), ignore_errors=True)
    run([os.path.join(root, 'tools', 'repak', 'repak.exe'), 'unpack', '-q', '-f', '-o',
         os.path.join(root, 'extract', 'pak0'), os.path.join(PAKS, 'pakchunk0-Windows.pak')])
    shutil.rmtree(os.path.join(root, 'extract', 'legacy'), ignore_errors=True)
    run([os.path.join(root, 'tools', 'retoc', 'retoc.exe'), 'to-legacy', '--no-shaders', '--version', 'UE5_7',
         PAKS, os.path.join(root, 'extract', 'legacy')], stdout=subprocess.DEVNULL)
    # 3. re-scanner les assets et refaire la sélection sûre
    run(PY + [os.path.join(root, 'scripts', 'scan_assets.py'), os.path.join(root, 'extract', 'legacy'),
              os.path.join(root, 'data', 'scan', 'all.json')])
    run(PY + [os.path.join(root, 'scripts', 'selection.py')])
    # 4. index du locres (unique.json / keys.json), comme prepare.py mais sans toucher aux lots
    sys.path.insert(0, os.path.join(root, 'scripts'))
    from locres import read_locres
    src = os.path.join(root, 'extract', 'pak0', 'X_Game', 'Content', 'Localization', 'Game')
    zh = read_locres(os.path.join(src, 'en', 'Game.locres')).as_dict()
    en = read_locres(os.path.join(src, 'en-US', 'Game.locres')).as_dict()
    han = re.compile(r'[\u4e00-\u9fff]')
    by_text = collections.defaultdict(list)
    for k, t in zh.items(): by_text[t].append(k)
    unique, keys = [], {}
    for t, ks in by_text.items():
        i = sid(t)
        unique.append({'id': i, 'zh': t, 'en_jeu': collections.Counter(en.get(k, '') for k in ks).most_common(1)[0][0],
                       'n': len(han.findall(t)), 'ns': sorted({k[0] for k in ks})[0] or 'ui'})
        for k in ks: keys[f'{k[0]}|{k[1]}'] = i
    json.dump(unique, open(os.path.join(root, 'data', 'unique.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    json.dump(keys, open(os.path.join(root, 'data', 'keys.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    # 5. textes nouveaux = tout ce qui doit être traduit et qui n'a pas encore de traduction
    done = {}
    for f in sorted(glob.glob(os.path.join(root, 'traductions', '*.json'))): done.update(json.load(open(f, encoding='utf-8')))
    need = {}
    for u in unique:
        if u['n'] and u['id'] not in done: need[u['zh']] = {'contexte': 'langue', 'en_jeu': u['en_jeu']}
    for s in json.load(open(os.path.join(root, 'data', 'scan', 'surs.json'), encoding='utf-8')):
        if sid(s['zh']) not in done:
            need.setdefault(s['zh'], {'contexte': ', '.join(f.rsplit('/', 1)[-1].replace('.uexp', '') for f in s['files'][:2])})
    for z in json.load(open(os.path.join(root, 'data', 'scan', 'dialogue_cles.json'), encoding='utf-8')).values():
        if sid(z) not in done: need.setdefault(z, {'contexte': 'dialogue'})
    p_ui = os.path.join(root, 'data', 'scan', 'cles_ui.json')
    if os.path.exists(p_ui):
        for z in json.load(open(p_ui, encoding='utf-8')).values():
            if sid(z) not in done: need.setdefault(z, {'contexte': 'interface'})
    # lexique à jour pour les traducteurs
    from index_zh import zh_par_id
    zh_by_id = zh_par_id()
    with open(os.path.join(root, 'data', 'lexique_court.tsv'), 'w', encoding='utf-8') as f:
        for i, e in sorted(done.items()):
            z = zh_by_id.get(i)
            if z and len(z) <= 12 and '\n' not in z and '\n' not in e: f.write(f'{z}\t{e}\n')
    if not need:
        print('aucun texte nouveau : lancer directement « construire »'); return
    nom = 'maj_' + datetime.date.today().strftime('%Y%m%d')
    items = sorted(({'id': sid(z), 'zh': z, **v} for z, v in need.items()), key=lambda i: (i['contexte'], i['zh']))
    json.dump(items, open(os.path.join(root, 'lots', nom + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    nb = sum(len(han.findall(i['zh'])) for i in items)
    print(f'{len(items)} textes nouveaux ({nb} caractères chinois) -> lots/{nom}.json')
    print(f'à traduire dans traductions/{nom}.json (règles : GLOSSARY.md), valider avec valider.py {nom}, puis « construire »')


def poser_proxy(v4, proxy):
    """Le lanceur du build 27260110 (10/12) supprime dwmapi.dll, même en lecture seule : lancer X_Game.exe sans passer par lui."""
    if os.path.exists(proxy): os.chmod(proxy, stat.S_IWRITE)
    shutil.copy(os.path.join(v4, 'dwmapi.dll'), proxy)


def ue4ss_en_place():
    """UE4SS v4 + notre mod : réinstalle si une mise à jour a remis la v3 des développeurs."""
    v4 = os.path.join(root, 'tools', 'UE4SS_v4.0.0', 'x')
    same = lambda a, b: os.path.exists(b) and hashlib.sha1(open(a, 'rb').read()).digest() == hashlib.sha1(open(b, 'rb').read()).digest()
    dll, proxy = os.path.join(WIN64, 'ue4ss', 'UE4SS.dll'), os.path.join(WIN64, 'dwmapi.dll')
    # le chargeur (dwmapi.dll) peut être celui de la v4 ou celui des développeurs (remis par l'outil Workshop) :
    # tous deux chargent ue4ss/UE4SS.dll, qui doit être la v4 (testé le 07/12)
    sha = lambda f: hashlib.sha1(open(f, 'rb').read()).hexdigest() if os.path.exists(f) else None
    if not os.path.exists(proxy) or sha(proxy) not in (sha(os.path.join(v4, 'dwmapi.dll')), V3_PROXY_SHA1):
        poser_proxy(v4, proxy)
    if not same(os.path.join(v4, 'ue4ss', 'UE4SS.dll'), dll):
        print('UE4SS v4 absent ou remplacé : réinstallation')
        if os.path.exists(os.path.join(WIN64, 'ue4ss')):
            shutil.copytree(os.path.join(WIN64, 'ue4ss'), os.path.join(root, 'backup', 'ue4ss_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S')))
            shutil.rmtree(os.path.join(WIN64, 'ue4ss'))
        shutil.copytree(os.path.join(v4, 'ue4ss'), os.path.join(WIN64, 'ue4ss'))
        poser_proxy(v4, proxy)
    mods = os.path.join(WIN64, 'ue4ss', 'Mods')
    if os.path.isdir(mods):
        with open(os.path.join(mods, 'mods.txt'), 'w', encoding='utf-8') as f:
            for m in ('CheatManagerEnablerMod', 'ConsoleCommandsMod', 'ConsoleEnablerMod', 'SplitScreenMod',
                      'LineTraceMod', 'BPML_GenericFunctions', 'BPModLoaderMod'): f.write(f'{m} : 0\n')
            f.write('\n; Built-in keybinds, do not move up!\nKeybinds : 1\n')
        shutil.rmtree(os.path.join(mods, 'SpiritRealmEN'), ignore_errors=True)   # ancien emplacement
    # notre mod vit hors de ue4ss/Mods : le jeu a supprimé ce dossier au lancement (09/12, build 27238145)
    lua = os.path.join(WIN64, LUA_DIR)
    dst = os.path.join(lua, 'SpiritRealmEN', 'scripts'); os.makedirs(dst, exist_ok=True)
    open(os.path.join(lua, 'mods.txt'), 'w', encoding='utf-8').write('SpiritRealmEN : 1\n')
    for f in glob.glob(os.path.join(root, 'mod', 'SpiritRealmEN', 'scripts', '*.lua')): shutil.copy(f, dst)
    ini = os.path.join(WIN64, 'ue4ss', 'UE4SS-settings.ini')
    txt = open(ini, encoding='utf-8').read()
    ligne = f'+ModsFolderPaths = ../{LUA_DIR}'
    if ligne not in txt:
        open(ini, 'w', encoding='utf-8').write(txt.replace('ModsFolderPath =\n', f'ModsFolderPath =\n{ligne}\n', 1))
    if ligne not in open(ini, encoding='utf-8').read(): sys.exit(f'UE4SS-settings.ini : impossible d\'ajouter « {ligne} »')


def construire(installer=True):
    ko = []
    for f in sorted(glob.glob(os.path.join(root, 'lots', '*.json'))):
        lot = os.path.basename(f)[:-5]
        if subprocess.run(PY + ['-I', os.path.join(root, 'scripts', 'valider.py'), lot], cwd=root, capture_output=True).returncode: ko.append(lot)
    if ko: sys.exit(f'lots non valides : {ko} (python -I -X utf8 scripts/valider.py <lot>)')
    print('tous les lots sont valides')
    run(PY + [os.path.join(root, 'scripts', 'assembler.py')])
    run(PY + [os.path.join(root, 'scripts', 'build_assets.py')])
    run(PY + [os.path.join(root, 'scripts', 'build_pak.py'), '--traduction', os.path.join(root, 'build', 'traduction.json'),
              '--zen', os.path.join(root, 'build', 'zen_assets')])
    run(PY + [os.path.join(root, 'scripts', 'complements_affichage.py')])
    run(PY + [os.path.join(root, 'scripts', 'build_ue4ss.py')])
    if not installer: return
    if jeu_ouvert(): sys.exit('construit dans build/dist, mais le jeu est ouvert : relancer « construire » une fois fermé')
    os.makedirs(ASSETMODS, exist_ok=True)             # même emplacement que l'outil Workshop : jamais deux copies
    for ext in ('.pak', '.utoc', '.ucas'):
        if os.path.exists(os.path.join(PAKS, MOD + ext)): os.remove(os.path.join(PAKS, MOD + ext))
        shutil.copy(os.path.join(root, 'build', 'dist', MOD + ext), ASSETMODS)
    ue4ss_en_place()
    json.dump(empreinte(), open(FP, 'w', encoding='utf-8'), indent=0)
    print('installé : pak de traduction + UE4SS v4 + mod SpiritRealmEN ; empreinte du jeu enregistrée')


def publier():
    """Prépare la mise à jour de l'objet Workshop ; l'envoi se fait par SteamCMD, avec le compte du propriétaire."""
    content = os.path.join(root, 'workshop', 'SpiritRealmEN', 'content')
    for ext in ('.pak', '.utoc', '.ucas'): shutil.copy(os.path.join(root, 'build', 'dist', MOD + ext), content)
    vis = sys.argv[2] if len(sys.argv) > 2 else '2'
    run([sys.executable, '-I', '-X', 'utf8', os.path.join(root, 'scripts', 'workshop_vdf.py'), WORKSHOP_ID, vis])
    print('envoyer avec (compte Steam du propriétaire, mot de passe et Steam Guard tapés à la main) :')
    print(f'& "{os.path.join(root, "tools", "steamcmd", "steamcmd.exe")}" +login <compte> +workshop_build_item '
          f'"{os.path.join(root, "workshop", "SpiritRealmEN", "mod.vdf")}" +quit')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'verifier'
    {'verifier': verifier, 'preparer': preparer, 'publier': publier,
     'construire': lambda: construire('--sans-installer' not in sys.argv)}.get(cmd, lambda: sys.exit(__doc__))()
