"""Zip of the display add-on (no game files): UE4SS v4 + the SpiritRealmEN Lua mod + install and launch scripts.

python -X utf8 scripts/paquet.py [version]  ->  build/release/SpiritRealmEN_NPCNames_addon.zip
The text translation itself is distributed through the Steam Workshop (pak mod), not here.
Run scripts/build_ue4ss.py (or maj.py construire) first: dict.lua and pinyin.lua are generated.

Layout, same as maj.py ue4ss_en_place (11/12, game 0.7.6.1):
- the Lua mod lives in Win64/SpiritRealmEN_ue4ss, declared in UE4SS-settings.ini: the game deletes ue4ss/Mods;
- the game launcher deletes dwmapi.dll (the UE4SS loader): SpiritRealmEN/play.cmd puts it back, then starts
  X_Game.exe without the launcher. It is set as the Steam launch option.
"""
import os, sys, zipfile, datetime

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(root, 'scripts'))
from jeu import build_id
build = build_id()
version = sys.argv[1] if len(sys.argv) > 1 else '0.7.6.1'
X = 'Windows/X_Game/Binaries/Win64'
LUA_DIR = 'SpiritRealmEN_ue4ss'
out_dir = os.path.join(root, 'build', 'release'); os.makedirs(out_dir, exist_ok=True)
out = os.path.join(out_dir, 'SpiritRealmEN_NPCNames_addon.zip')

README = f"""Spirit Realm - display add-on for the English translation
==========================================================
Built {datetime.date.today():%Y-%m-%d} for game version {version} (Steam build {build}).

Shows NPC names in pinyin ("Wu Wei" instead of the Chinese characters), sect titles, relationship levels,
tooltips, affixes, meridians and the labels the game's code compares internally. It works at display time
only: the game's logic still sees the original Chinese names, so quests keep working.

Requires the text translation from the Steam Workshop: "English Translation (Full Retranslation)"
https://steamcommunity.com/sharedfiles/filedetails/?id=3852359049

Install (game and launcher closed)
1. Install the Workshop mod first, and run the Mod update in the game launcher.
2. Extract this zip anywhere, then double-click install.cmd. It finds the game through Steam, moves the game's
   UE4SS v3 aside (it crashes on this engine), copies the add-on, and puts the launch option in the clipboard.
   If the game is not found: install.cmd "D:\\SteamLibrary\\steamapps\\common\\SpiritRealm"
3. Steam > Spirit Realm > Properties > Launch options: paste. It looks like this:
     "C:\\...\\SpiritRealm\\SpiritRealmEN\\play.cmd" %command%
   Since 0.7.6.1 the game launcher deletes dwmapi.dll, the file that loads UE4SS. play.cmd puts it back and
   starts the game directly, without the launcher.
4. Launch the game from Steam. Keep the language on Simplified Chinese.

Mod updates and the crash fix are in the game launcher: to use it, clear the launch option, run it once,
then set the launch option again.

After a game update, or "Verify integrity of game files", the old "ue4ss" folder may come back: run install.cmd again.

Uninstall
- Clear the launch option, delete the "SpiritRealmEN" folder, Windows\\X_Game\\Binaries\\Win64\\dwmapi.dll,
  the "ue4ss" and "{LUA_DIR}" folders next to it, then Steam > Verify integrity of game files.

Credits
- UE4SS v4.0.0 (MIT license, see ue4ss\\LICENSE): https://github.com/UE4SS-RE/RE-UE4SS
- Translation AI-assisted (Claude), checked by scripts and playtesting.
"""

PLAY = r"""@echo off
rem Steam launch option:  "<game folder>\SpiritRealmEN\play.cmd" %command%
rem The game launcher deletes dwmapi.dll (the UE4SS loader): put it back, then start the game without the launcher.
set "WIN=%~dp0..\Windows"
set "DLL=%WIN%\X_Game\Binaries\Win64\dwmapi.dll"
if exist "%DLL%" attrib -r "%DLL%"
copy /y "%~dp0dwmapi.dll" "%DLL%" >nul
start "" /d "%WIN%" "%WIN%\X_Game.exe"
""".replace('\n', '\r\n')

v4 = os.path.join(root, 'tools', 'UE4SS_v4.0.0', 'x')
ini = open(os.path.join(v4, 'ue4ss', 'UE4SS-settings.ini'), encoding='utf-8').read()
ligne = f'+ModsFolderPaths = ../{LUA_DIR}'
ini = ini.replace('ModsFolderPath =\n', f'ModsFolderPath =\n{ligne}\n', 1)
if ligne not in ini: sys.exit('UE4SS-settings.ini: ModsFolderPath line not found')
# values of the install tested on 0.7.6.1 (UE 5.8, unknown to UE4SS v4.0.0, so the version is set by hand)
for a, b in (('bUseUObjectArrayCache = false', 'bUseUObjectArrayCache = true'), ('MajorVersion = \n', 'MajorVersion = 5\n'),
             ('MinorVersion = \n', 'MinorVersion = 8\n'), ('MaxMemoryUsageDuringAssetLoading = 80', 'MaxMemoryUsageDuringAssetLoading = 85'),
             ('EnableDumping = 1', 'EnableDumping = 0')):
    if ini.count(a) != 1: sys.exit(f'UE4SS-settings.ini: "{a.strip()}" not found')
    ini = ini.replace(a, b)
mods = ''.join(f'{m} : 0\n' for m in ('CheatManagerEnablerMod', 'ConsoleCommandsMod', 'ConsoleEnablerMod',
                                      'SplitScreenMod', 'LineTraceMod', 'BPML_GenericFunctions', 'BPModLoaderMod'))
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.write(os.path.join(v4, 'dwmapi.dll'), f'{X}/dwmapi.dll')
    z.write(os.path.join(v4, 'dwmapi.dll'), 'SpiritRealmEN/dwmapi.dll')
    z.writestr('SpiritRealmEN/play.cmd', PLAY)
    for dp, _, fs in os.walk(os.path.join(v4, 'ue4ss')):
        for f in fs:
            p = os.path.join(dp, f); rel = os.path.relpath(p, v4).replace('\\', '/')
            if rel not in ('ue4ss/Mods/mods.txt', 'ue4ss/UE4SS-settings.ini'): z.write(p, f'{X}/{rel}')
    z.writestr(f'{X}/ue4ss/UE4SS-settings.ini', ini)
    z.writestr(f'{X}/ue4ss/Mods/mods.txt', mods + '\n; Built-in keybinds, do not move up!\nKeybinds : 1\n')
    z.writestr(f'{X}/{LUA_DIR}/mods.txt', 'SpiritRealmEN : 1\n')
    for f in ('main.lua', 'dict.lua', 'pinyin.lua'):
        z.write(os.path.join(root, 'mod', 'SpiritRealmEN', 'scripts', f), f'{X}/{LUA_DIR}/SpiritRealmEN/scripts/{f}')
    inst = os.path.join(root, 'mod', 'installer')
    z.writestr('install.cmd', open(os.path.join(inst, 'install.cmd'), encoding='utf-8').read().replace('\r\n', '\n').replace('\n', '\r\n'))
    z.writestr('SpiritRealmEN/install.ps1', open(os.path.join(inst, 'install.ps1'), encoding='utf-8').read().replace('\r\n', '\n').replace('\n', '\r\n'))
    z.writestr('README.txt', README.replace('\n', '\r\n'))
print(out, f'{os.path.getsize(out) / 1e6:.1f} MB (game {version}, build {build})')
