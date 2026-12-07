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
version = sys.argv[3] if len(sys.argv) > 3 else '0.7.5'   # version affichée dans le menu du jeu (« Version: 0.7.5 »)

desc = f"""[h1]Full English retranslation[/h1]
A complete fan retranslation of Spirit Realm into English, with consistent xianxia terminology and short wording that fits the boxes.

[b]What's translated[/b]
[list]
[*]The entire language file (about 17,000 lines): menus, items, techniques, quests, descriptions, everyday dialogue.
[*]Text the official English never covered: talents, quest objectives, buffs, pet skills, breakthrough messages, interface labels.
[*]Around 1,200 story dialogue lines missing from the localization.
[/list]

[b]How to use[/b]
[list]
[*]Subscribe, open the Workshop tool and click "Update Mod", then start the game.
[*]Keep the game language on [b]Simplified Chinese[/b]: that setting now displays English.
[/list]

[b]Important[/b]
[list]
[*]Made for game version {version} (Steam build {build}). After a game update, unsubscribe and run "Update Mod" until a new version is posted, or the old files may break the game.
[*]NPC names still show in Chinese (they come from the game code).
[*]The font's Latin letters are monospaced, so spacing looks wide.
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
\t"changenote"\t\t"Version for game build {build}."
}}
'''
open(os.path.join(W, 'mod.vdf'), 'w', encoding='utf-8').write(vdf)
print(os.path.join(W, 'mod.vdf'), f'(publishedfileid {pid}, visibility {vis}, build {build})')
