"""Pour chaque terme sensible, liste les rendus anglais rencontrés dans les traductions."""
import os, json, glob, re, collections
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
uniq = {u['id']: u for u in json.load(open(os.path.join(root, 'data', 'unique.json'), encoding='utf-8'))}
tr = {}
for f in glob.glob(os.path.join(root, 'traductions', '*.json')): tr.update(json.load(open(f, encoding='utf-8')))
TERMS = {
 '设计图': r'Blueprint|Schematic|Design', '制造图': r'Blueprint|Plan|Schematic', '制作图': r'Blueprint|Plan|Schematic',
 '极品': r'Prime|Top|Supreme|Peak|Ultimate', '上品': r'High|Upper|Superior', '中品': r'Mid|Middle|Medium', '下品': r'Low|Lower|Inferior',
 '品符箓师': r'Rank|Grade|Tier', '阶': r'Tier|Rank|Grade|Level', '前期': r'Early|Initial|Pre', '初期': r'Early|Initial',
 '后期': r'Late|Later', '圆满': r'Peak|Perfection|Complete', '洞虚': r'Void \w+|Dongxu', '玄岩': r'Mystic Rock|Xuanyan|Dark Rock',
 '时辰': r'[Ss]hichen|hours?', '灵器': r'Spirit Artifact|Artifact', '法器': r'Magic Artifact|Artifact|Magic Tool',
 '天玄商会': r'Merchant Guild|Chamber of Commerce|Merchant', '层': r'Layer|Level|Floor|Stage', '小成': r'Minor|Small', '大成': r'Great|Major',
}
for term, rx in TERMS.items():
    c = collections.Counter()
    ex = {}
    for i, t in tr.items():
        if i in uniq and term in uniq[i]['zh']:
            for m in re.findall(rx, t): c[m] += 1; ex.setdefault(m, f"{uniq[i]['zh']} -> {t}")
    if len(c) > 1: print(f'{term}: ' + ' | '.join(f'{k}×{v} (ex. {ex[k]})' for k, v in c.most_common()))
