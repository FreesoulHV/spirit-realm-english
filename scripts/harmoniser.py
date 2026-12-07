"""Applique les décisions de cohérence entre lots, directement dans traductions/*.json.
Chaque règle : (terme chinois présent dans le texte source, motif anglais, remplacement, terme chinois exclu)."""
import os, json, glob, re
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
uniq = {u['id']: u for u in json.load(open(os.path.join(root, 'data', 'unique.json'), encoding='utf-8'))}
RULES = [
    ('设计图', r'\bSchematics?\b|\bDesigns?\b', 'Blueprint', None),
    ('制作图', r'\bCrafting Plan\b|\bSchematics?\b|\bPlan\b', 'Blueprint', None),
    ('图纸', r'\bSchematics?\b|\bPlans?\b', 'Blueprint', None),
    ('极品', r'\bSupreme[- ]Grade\b|\bSupreme\b(?= Grade)', 'Top-Grade', None),
    ('极品', r'\bPrime\b', 'Top-Grade', None),
    ('圆满', r'Reach Great Perfection (\w[\w ]*?)$', r'Reach Peak \1', '大圆满'),
    ('圆满', r'\bGreat Perfection\b', 'Peak', '大圆满'),
    ('灵器', r'(?<!Spirit )\bArtifact\b', 'Spirit Artifact', '法器'),
    ('凝气', r'\bQi Condensation Level\b', 'Qi Condensation Layer', None),
    ('中品', r'\bMiddle[- ]Grade\b', 'Mid-Grade', None),
]
changed = 0
for f in sorted(glob.glob(os.path.join(root, 'traductions', '*.json'))):
    d = json.load(open(f, encoding='utf-8')); n = 0
    for i, t in d.items():
        zh = uniq[i]['zh']; new = t
        for term, rx, rep, excl in RULES:
            if term in zh and not (excl and excl in zh):
                new = re.sub(rx, rep, new)
        new = new.replace('Top-Grade Grade', 'Top-Grade').replace('Top-Grade-Grade', 'Top-Grade')
        if new != t:
            print(f'  {zh} : {t}  =>  {new}'); d[i] = new; n += 1
    json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=0); changed += n
print('corrigés :', changed)
