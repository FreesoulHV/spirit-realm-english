"""Pack de test : prouve que le jeu charge un pack ajouté, et dit quelle culture il lit.

- en/Game.locres    (culture native, celle du réglage « chinois ») -> « [M1] » + texte anglais du jeu
- en-US/Game.locres (réglage « English »)                          -> « [M2] » + texte anglais du jeu
- puis un marqueur par culture candidate (zh-Hans, zh-CN, zh, zh-Hans-CN, fr, fr-FR, zh-Hant)
"""
import sys, os, shutil, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from locres import read_locres, write_locres

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(root, 'extract', 'pak0', 'X_Game', 'Content', 'Localization', 'Game')
stage = os.path.join(root, 'build', 'pakchunk99-Windows_P')
shutil.rmtree(stage, ignore_errors=True)
english = read_locres(os.path.join(src, 'en-US', 'Game.locres')).as_dict()

CULTURES = [('en', '[M1] '), ('en-US', '[M2] '), ('zh-Hans', '[M3] '), ('zh-CN', '[M4] '),
            ('zh', '[M5] '), ('zh-Hans-CN', '[M6] '), ('fr', '[M7] '), ('fr-FR', '[M8] '), ('zh-Hant', '[M9] ')]
base_loc = os.path.join(src, 'en', 'Game.locres')  # mêmes clés et hachages dans toutes les cultures
for culture, tag in CULTURES:
    loc = read_locres(base_loc)
    loc.map_texts(lambda k, t: tag + english.get(k, t))
    out = os.path.join(stage, 'X_Game', 'Content', 'Localization', 'Game', culture)
    os.makedirs(out, exist_ok=True)
    write_locres(loc, os.path.join(out, 'Game.locres'))

repak = os.path.join(root, 'tools', 'repak', 'repak.exe')
subprocess.run([repak, 'pack', '--version', 'V11', '-m', '../../../', stage, os.path.join(root, 'build', 'pakchunk99-Windows_P.pak')], check=True)
print(os.path.join(root, 'build', 'pakchunk99-Windows_P.pak'))
