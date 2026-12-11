"""Écrit workshop/SpiritRealmEN/mod.vdf pour SteamCMD (workshop_build_item).

python -I -X utf8 scripts/workshop_vdf.py [publishedfileid] [visibility]
  publishedfileid : 0 au premier envoi ; ensuite l'identifiant attribué par Steam (mise à jour du même objet)
  visibility      : 0 public, 1 amis, 2 privé (défaut), 3 non répertorié
"""
import os, sys, re

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(root, 'workshop', 'SpiritRealmEN')
pid = sys.argv[1] if len(sys.argv) > 1 else '0'
vis = sys.argv[2] if len(sys.argv) > 2 else '2'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jeu import build_id
build = build_id()
version = sys.argv[3] if len(sys.argv) > 3 else '0.7.6.1'   # version affichée dans le menu du jeu (« Version: 0.7.5 »)

desc = f"""[h1]Full English retranslation[/h1]
A complete fan retranslation of Spirit Realm into English, with consistent xianxia terminology and short wording that fits the boxes.

[b]What's translated[/b]
[list]
[*]The entire language file (about 17,000 lines): menus, items, techniques, quests, descriptions, everyday dialogue.
[*]Text the official English never covered: talents, quest objectives, buffs, pet skills, breakthrough messages, interface labels.
[*]About 2,800 story dialogue lines missing from the localization, including the scenes added or rewritten in 0.7.6.
[*]Array and talisman blueprints, forge plans and pill recipes.
[/list]

[b]How to use[/b]
[list]
[*]Subscribe, run the Mod update in the game launcher (since 0.7.6.1), then start the game.
[*]Keep the game language on [b]Simplified Chinese[/b]: that setting now displays English.
[/list]

[b]Important[/b]
[list]
[*]Made for game version {version} (Steam build {build}). After a game update, unsubscribe and run the Mod update until a new version is posted, or the old files may break the game.
[*]NPC names still show in Chinese (they come from the game code). A full version that also shows them in pinyin is on GitHub: FreesoulHV/spirit-realm-english.
[*]The font's Latin letters are monospaced, so spacing looks wide.
[/list]

[b]Crash on load after the 0.7.6 update (with or without mods)[/b]
[list]
[*]Use the crash fix in the game launcher (0.7.6.1), and keep DLSS Frame Generation off.
[*]If it still crashes, delete %LOCALAPPDATA%\\X_Game\\Saved\\Config\\Windows\\Engine.ini (the game recreates it). The old file keeps plugin folders from the previous engine version.
[/list]

[b]Disclosure[/b]: AI-assisted translation (Claude), checked by validation scripts and playtesting. Feedback and screenshots welcome."""


def q(s):
    # le lecteur KeyValues de SteamCMD ne gère pas les échappements : pas de guillemets, chemins en « / »
    return s.replace('\\', '/').replace('"', "'")


vdf = f'''"workshopitem"
{{
\t"appid"\t\t"2799930"
\t"publishedfileid"\t\t"{pid}"
\t"contentfolder"\t\t"{q(os.path.join(W, 'content'))}"
\t"previewfile"\t\t"{q(os.path.join(W, 'preview.jpg'))}"
\t"visibility"\t\t"{vis}"
\t"title"\t\t"English Translation (Full Retranslation)"
\t"description"\t\t"{q(desc)}"
\t"changenote"\t\t"Updated for game {version} (build {build}): 358 new story lines, the 0.7.6.1 patch notes, and fixes to the Golden Core tempering screen, Seclusion Tower and root descriptions."
}}
'''
open(os.path.join(W, 'mod.vdf'), 'w', encoding='utf-8').write(vdf)
print(os.path.join(W, 'mod.vdf'), f'(publishedfileid {pid}, visibility {vis}, build {build})')
