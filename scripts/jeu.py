"""Emplacement du jeu (Steam app 2799930), trouvé sur n'importe quelle machine.

Ordre : variable d'environnement SPIRIT_REALM_DIR (dossier « SpiritRealm »), sinon bibliothèques Steam
(registre -> steamapps/libraryfolders.vdf -> appmanifest_2799930.acf).
"""
import os, re

APPID = '2799930'


def _steam_root():
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Valve\Steam') as k:
            return winreg.QueryValueEx(k, 'SteamPath')[0]
    except OSError:
        return r'C:\Program Files (x86)\Steam'


def _libraries():
    root = _steam_root()
    libs = [root]
    vdf = os.path.join(root, 'steamapps', 'libraryfolders.vdf')
    if os.path.exists(vdf):
        libs += [p.replace('\\\\', '\\') for p in re.findall(r'"path"\s+"([^"]+)"', open(vdf, encoding='utf-8').read())]
    return libs


def manifest():
    """Chemin de appmanifest_2799930.acf (contient le numéro de build Steam)."""
    for lib in _libraries():
        p = os.path.join(lib, 'steamapps', f'appmanifest_{APPID}.acf')
        if os.path.exists(p): return p
    raise SystemExit('Spirit Realm introuvable dans les bibliothèques Steam (définir SPIRIT_REALM_DIR)')


def install_dir():
    """Dossier « SpiritRealm » (celui qui contient Windows\\X_Game)."""
    env = os.environ.get('SPIRIT_REALM_DIR')
    if env: return env
    m = manifest()
    name = re.search(r'"installdir"\s+"([^"]+)"', open(m, encoding='utf-8').read()).group(1)
    return os.path.join(os.path.dirname(m), 'common', name)


def build_id():
    return re.search(r'"buildid"\s+"(\d+)"', open(manifest(), encoding='utf-8').read()).group(1)


GAME = os.path.join(install_dir(), 'Windows', 'X_Game')
PAKS = os.path.join(GAME, 'Content', 'Paks')
WIN64 = os.path.join(GAME, 'Binaries', 'Win64')
WORKSHOP_CONTENT = os.path.join(os.path.dirname(os.path.dirname(install_dir())), 'workshop', 'content', APPID)
