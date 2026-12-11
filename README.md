# Spirit Realm (灵境): fan English translation

A full English retranslation of the Steam game **Spirit Realm** (app 2799930), with the toolchain to rebuild it
after every game update. **Up to date for game 0.7.6.1** (Steam build 27288517).

| Part | Where | What you get |
|---|---|---|
| **Text mod** | [Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3852359049) | The whole language file, plus talents, quest objectives, buffs, pet skills, interface labels, recipes, the Golden Core tempering screen and over 3,000 story dialogue lines the official English never covered. |
| **Display add-on** (optional) | [GitHub releases](https://github.com/FreesoulHV/spirit-realm-english/releases/latest) | A UE4SS script, applied at display time: NPC names in pinyin, sect titles, relationship levels, tooltips, affixes, meridians, and the labels the game's code compares internally. |

This repository contains **no game files and no Chinese game text**: only scripts, the English translations
(indexed by a hash of the Chinese source) and the glossary. Everything else is rebuilt from your own copy of the game.

## Screenshots

| Text mod | Text mod + display add-on |
|---|---|
| ![Dialogue: the NPC name stays in Chinese](workshop/screenshots/07_dialogue.jpeg) | ![NPC name and sect title in English](workshop/screenshots/06_npc_name.jpeg) |

| | |
|---|---|
| ![Item tooltip with set bonus](workshop/screenshots/02_item_tooltip_set_bonus.jpeg) | ![Character sheet](workshop/screenshots/03_character_sheet.jpeg) |
| ![Talent: Heaven-grade spirit root](workshop/screenshots/01_talent_heaven_grade_spirit_root.jpeg) | ![Equipment screen](workshop/screenshots/04_equipment_screen.jpeg) |

## Players

1. Subscribe to the Workshop item, then run the **Mod update** in the game launcher that opens when you start the
   game from Steam (since 0.7.6.1).
2. Keep the game language on **Simplified Chinese**: that setting now displays English.
3. Optional, display add-on (game and launcher closed): download
   [SpiritRealmEN_NPCNames_addon.zip](https://github.com/FreesoulHV/spirit-realm-english/releases/latest/download/SpiritRealmEN_NPCNames_addon.zip),
   extract it anywhere and double-click `install.cmd`. It finds the game through Steam, moves the game's UE4SS v3
   aside, copies the add-on and puts the launch option in the clipboard: paste it in Steam > Spirit Realm >
   Properties > Launch options. It reads `"<game folder>\SpiritRealmEN\play.cmd" %command%`: since 0.7.6.1 the
   game launcher deletes `dwmapi.dll`, the file that loads UE4SS, and `play.cmd` puts it back before starting the
   game. To update mods, clear the launch option, run the launcher once, then set it back.

After a game update the mod may be out of date: unsubscribe and run the Mod update again until a new version is posted.

## How it works

| Part | What it does |
|---|---|
| Language file | The "Simplified Chinese" setting reads the native culture `en`; the mod ships an English `Game.locres` for it, plus over 3,000 dialogue keys the developers never exported. |
| Patched assets | ~1,170 data tables, screens and dialogue graphs patched in place: talent names, quest texts, buffs... Strings change length, so export sizes are recomputed; blueprint bytecode is patched at equal size only. |
| Safety rule | A Chinese string is translated **only** if it appears solely in data (tables, screens, dialogue). The game uses many Chinese strings as identifiers (`气血上限`, max HP, appears in 189 logic files): translating those breaks mechanics. |
| Display add-on | UE4SS hooks `TextBlock:SetText` and swaps the text at display time (dictionary, then pinyin for names). The game's logic still sees the Chinese names. |

## Building from source

Requirements: Windows, Python 3.11+, Spirit Realm installed through Steam (found automatically; or set `SPIRIT_REALM_DIR`).

```
python -X utf8 scripts/setup_tools.py          # retoc, repak, UE4SS v4, pypinyin, pillow -> tools/
python -X utf8 scripts/maj.py preparer         # game closed: extract (~60 GB, ~10 min), scan, list new texts
python -X utf8 scripts/maj.py construire       # validate, build the pak + assets + add-on tables, install locally
python -X utf8 scripts/paquet.py               # display add-on zip -> build/release/
```

`maj.py verifier` tells you whether the game changed since the last build.

### After a game update

1. `maj.py preparer` writes `lots/maj_<date>.json` with **only the new texts** (existing translations are reused by hash).
2. Translate them into `traductions/maj_<date>.json` (`{"id": "English"}`), following [GLOSSARY.md](GLOSSARY.md).
3. `python -I -X utf8 scripts/valider.py maj_<date>` checks tags, leftover Chinese and length.
4. `maj.py construire`, test in game, then `maj.py publier 0` prints the SteamCMD command to update the Workshop item
   (the item owner types their own password and Steam Guard code).
   SteamCMD logs in with the same account as the Steam client, which then loses its cloud connection:
   **restart Steam before playing**, and never "Play anyway" on an "Unable to Sync" warning.

## Repository layout

| Path | Content |
|---|---|
| `scripts/` | the whole toolchain (French comments) |
| `traductions/` | English translations, `{sha1(chinese)[:10]: english}`; `zz_corrections.json` wins over the rest |
| `data/traductions_bytecode.json` | the in-code messages (81 in 28 files), replaced at equal byte size |
| `mod/SpiritRealmEN/scripts/main.lua` | the display add-on (its `dict.lua` is generated, keyed by FNV-1a hashes) |
| `mod/installer/` | `install.cmd` / `install.ps1`, shipped in the add-on zip |
| `GLOSSARY.md` | terminology and style rules (golden rule: the shortest clear wording) |
| `workshop/` | Workshop preview and screenshots |

## Known pitfalls

- A one-character "string" found in an asset is almost always random bytes: never patched.
- Dialogue graph **node names** are never translated (the logic may look them up by name).
- The game ships UE4SS **v3**, which does not support Unreal 5.7+ and crashes with text hooks; the add-on needs v4.0.0,
  with the engine version set by hand (5.8) in `UE4SS-settings.ini`.
- Since 0.7.6.1 the game launcher deletes `dwmapi.dll` at every start, and the game deletes `ue4ss/Mods`: the Lua mod
  lives in `Win64/SpiritRealmEN_ue4ss` (declared in `UE4SS-settings.ini`) and `play.cmd` restores the loader.
- The Workshop tool copies pak mods into `Content/Paks/AssetMods/` and turns the developers' `aaa.dll` into `dwmapi.dll`.

## Credits and license

Translation AI-assisted (Claude), checked by validation scripts and playtesting.
Scripts and translations: MIT (see `LICENSE`). Spirit Realm and its content belong to its developers; this project
ships no game files. Third-party tools are downloaded from their official releases: retoc and repak (trumank),
UE4SS (UE4SS-RE, MIT).
