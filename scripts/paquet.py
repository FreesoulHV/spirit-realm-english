"""Zip of the NPC names add-on (no game files): UE4SS v4 + the SpiritRealmEN Lua mod.

python -X utf8 scripts/paquet.py  ->  build/release/SpiritRealmEN_NPCNames_addon.zip
The text translation itself is distributed through the Steam Workshop (pak mod), not here.
Run scripts/build_ue4ss.py (or maj.py construire) first: dict.lua and pinyin.lua are generated.
"""
import os, sys, zipfile, datetime

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(root, 'scripts'))
from jeu import build_id
build = build_id()
X = 'Windows/X_Game/Binaries/Win64'
out_dir = os.path.join(root, 'build', 'release'); os.makedirs(out_dir, exist_ok=True)
out = os.path.join(out_dir, 'SpiritRealmEN_NPCNames_addon.zip')

README = f"""Spirit Realm - NPC names add-on (English translation)
=====================================================
Built {datetime.date.today():%Y-%m-%d} for game build {build} (version 0.7.5).

Shows NPC names in pinyin ("Wu Wei" instead of the Chinese characters), sect titles, relationship levels
and the few labels the game's code compares internally. It works at display time only: the game's logic
still sees the original Chinese names, so quests keep working.

Requires the text translation from the Steam Workshop: "English Translation (Full Retranslation)"
https://steamcommunity.com/sharedfiles/filedetails/?id=3852359049

Install
1. Open the game folder: Steam > Spirit Realm > Manage > Browse local files (folder "SpiritRealm").
2. In SpiritRealm\\Windows\\X_Game\\Binaries\\Win64, DELETE the existing "ue4ss" folder.
   The game ships UE4SS v3.0.1, which does not support this engine version and crashes with this add-on.
3. Extract this zip into the SpiritRealm folder, so that its "Windows" folder merges with the game's.
4. Launch the game. Keep the language on Simplified Chinese.

Notes
- The Workshop updater turns the game's aaa.dll into dwmapi.dll. That is fine: it still loads ue4ss\\UE4SS.dll (v4).
- After a game update, or "Verify integrity of game files", the old "ue4ss" folder comes back: redo steps 2 and 3.

Uninstall
- Delete Windows\\X_Game\\Binaries\\Win64\\dwmapi.dll and the "ue4ss" folder, then Steam > Verify integrity of game files.

Credits
- UE4SS v4.0.0 (MIT license, see ue4ss\\LICENSE): https://github.com/UE4SS-RE/RE-UE4SS
- Translation AI-assisted (Claude), checked by scripts and playtesting.
"""

v4 = os.path.join(root, 'tools', 'UE4SS_v4.0.0', 'x')
mods = ''.join(f'{m} : 0\n' for m in ('CheatManagerEnablerMod', 'ConsoleCommandsMod', 'ConsoleEnablerMod',
                                      'SplitScreenMod', 'LineTraceMod', 'BPML_GenericFunctions', 'BPModLoaderMod'))
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.write(os.path.join(v4, 'dwmapi.dll'), f'{X}/dwmapi.dll')
    for dp, _, fs in os.walk(os.path.join(v4, 'ue4ss')):
        for f in fs:
            p = os.path.join(dp, f); rel = os.path.relpath(p, v4).replace('\\', '/')
            if rel != 'ue4ss/Mods/mods.txt': z.write(p, f'{X}/{rel}')
    z.writestr(f'{X}/ue4ss/Mods/mods.txt', mods + 'SpiritRealmEN : 1\n\n; Built-in keybinds, do not move up!\nKeybinds : 1\n')
    for f in ('main.lua', 'dict.lua', 'pinyin.lua'):
        z.write(os.path.join(root, 'mod', 'SpiritRealmEN', 'scripts', f), f'{X}/ue4ss/Mods/SpiritRealmEN/scripts/{f}')
    z.writestr('README.txt', README)
print(out, f'{os.path.getsize(out) / 1e6:.1f} MB (build {build})')
