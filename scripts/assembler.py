"""Fusionne traductions/*.json ({id: anglais}) en build/traduction.json ({"ns|clé": anglais}).
Un même texte chinois a un seul id : sa traduction s'applique à toutes ses occurrences."""
import os, json, glob
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
by_id = {}
for f in sorted(glob.glob(os.path.join(root, 'traductions', '*.json'))):
    d = json.load(open(f, encoding='utf-8')); by_id.update(d); print(f'{os.path.basename(f)} : {len(d)}')
keys = json.load(open(os.path.join(root, 'data', 'keys.json'), encoding='utf-8'))
out = {k: by_id[i] for k, i in keys.items() if i in by_id}
os.makedirs(os.path.join(root, 'build'), exist_ok=True)
json.dump(out, open(os.path.join(root, 'build', 'traduction.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print(f'textes distincts traduits : {len(by_id)} | lignes du jeu couvertes : {len(out)}/{len(keys)}')
