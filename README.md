# Spirit Realm (灵境): fan English translation

A full English retranslation of the Steam game **Spirit Realm** (app 2799930), with the toolchain to rebuild it
after every game update.

- **Text mod** (Steam Workshop): [English Translation (Full Retranslation)](https://steamcommunity.com/sharedfiles/filedetails/?id=3852359049).
  The whole language file, plus talents, quest objectives, buffs, pet skills, interface labels and ~1,200 story
  dialogue lines the official English never covered.
- **NPC names add-on** (GitHub releases): a UE4SS script that shows NPC names in pinyin ("Wu Wei") and translates
  the few labels the game's code compares internally. Optional, installed by hand.

This repository contains **no game files and no Chinese game text**: only scripts, the English translations
(indexed by a hash of the Chinese source) and the glossary. Everything else is rebuilt from your own copy of the game.

## Players

1. Subscribe to the Workshop item. In Steam, click **Play**, pick the third launch option
   (更新创意工坊模组, the Workshop updater), click the blue **更新Mod** button, close the tool.
2. Launch the game normally and keep the language on **Simplified Chinese**: that setting now displays English.
3. Optional, NPC names: download `SpiritRealmEN_NPCNames_addon.zip` from the releases, then follow its `README.txt`
   (replace the game's `ue4ss` folder, copy `dwmapi.dll`). It needs UE4SS v4, included.

After a game update the mod may be out of date: unsubscribe and run the updater again until a new version is posted.

## How it works

| Part | What it does |
|---|---|
| Language file | The "Simplified Chinese" setting reads the native culture `en`; the mod ships an English `Game.locres` for it, plus ~1,200 dialogue keys the developers never exported. |
| Patched assets | ~400 data tables, screens and dialogue graphs patched in place: talent names, quest texts, buffs... Strings change length, so export sizes are recomputed; blueprint bytecode is patched at equal size only. |
| Safety rule | A Chinese string is translated **only** if it appears solely in data (tables, screens, dialogue). The game uses many Chinese strings as identifiers (`气血上限`, max HP, appears in 189 logic files): translating those breaks mechanics. |
| NPC names add-on | UE4SS hooks `TextBlock:SetText` and swaps the text at display time (dictionary, then pinyin for names). The game's logic still sees the Chinese names. |

## Building from source

Requirements: Windows, Python 3.11+, Spirit Realm installed through Steam (found automatically; or set `SPIRIT_REALM_DIR`).

```
python -X utf8 scripts/setup_tools.py          # retoc, repak, UE4SS v4, pypinyin, pillow -> tools/
python -X utf8 scripts/maj.py preparer         # game closed: extract (~60 GB, ~10 min), scan, list new texts
python -X utf8 scripts/maj.py construire       # validate, build the pak + assets + add-on tables, install locally
python -X utf8 scripts/paquet.py               # names add-on zip -> build/release/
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
| `data/traductions_bytecode.json` | the 36 in-code messages, replaced at equal byte size |
| `mod/SpiritRealmEN/scripts/main.lua` | the NPC names add-on (its `dict.lua` is generated, keyed by FNV-1a hashes) |
| `GLOSSARY.md` | terminology and style rules (golden rule: the shortest clear wording) |
| `workshop/` | Workshop preview and screenshots |

## Known pitfalls

- A one-character "string" found in an asset is almost always random bytes: never patched.
- Dialogue graph **node names** are never translated (the logic may look them up by name).
- The game ships UE4SS **v3.0.1**, which does not support Unreal 5.7 and crashes with text hooks; the add-on needs v4.0.0.
- The Workshop tool copies pak mods into `Content/Paks/AssetMods/` and turns the developers' `aaa.dll` into `dwmapi.dll`.

## Credits and license

Translation AI-assisted (Claude), checked by validation scripts and playtesting.
Scripts and translations: MIT (see `LICENSE`). Spirit Realm and its content belong to its developers; this project
ships no game files. Third-party tools are downloaded from their official releases: retoc and repak (trumank),
UE4SS (UE4SS-RE, MIT).
