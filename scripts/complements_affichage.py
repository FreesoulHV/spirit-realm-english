"""Compléments du dictionnaire d'affichage (phase 4) : textes vus en jeu hors de nos lots.

python -X utf8 scripts/complements_affichage.py  ->  data/affichage_complements.json
  - points d'acupuncture et méridiens (tables DT_QJBM) : pinyin en un mot (« Hegu »), méridiens traduits
  - libellés relevés par le diagnostic (menu de construction, plantation, relations...)
"""
import os, sys, json, re
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(root, 'tools', 'pylib'))
from pypinyin import lazy_pinyin

ORGANE = {'肺': 'Lung', '脾': 'Spleen', '心包': 'Pericardium', '心': 'Heart', '肾': 'Kidney', '肝': 'Liver', '胆': 'Gallbladder',
          '胃': 'Stomach', '三焦': 'Triple Burner', '大肠': 'Large Intestine', '小肠': 'Small Intestine', '膀胱': 'Bladder'}
def py(s): return ''.join(lazy_pinyin(s)).capitalize()

out = {}
occ = json.load(open(os.path.join(root, 'data', 'scan', 'plausibles.json'), encoding='utf-8'))
points = {x['text'] for x in occ if 'DT_QJBM' in x['file'] and re.fullmatch(r'[一-鿿]{2,6}', x['text'])}
for p in points:
    if p.endswith('经'):                                  # méridien : 太阴肺经 -> Taiyin Lung Meridian
        body = p[:-1]
        for org in sorted(ORGANE, key=len, reverse=True):
            if body.endswith(org): out[p] = f'{py(body[:-len(org)])} {ORGANE[org]} Meridian'; break
        else: out[p] = f'{py(body)} Meridian'
    elif p.endswith('脉') and len(p) <= 4:                # vaisseau : 任脉 -> Ren Vessel
        out[p] = f'{py(p[:-1])} Vessel'
    else:
        out[p] = py(p)                                    # point : 合谷 -> Hegu
out.update({
    '房梁': 'Beam', '家具': 'Furniture', '楼梯': 'Stairs', '斗拱': 'Bracket', '柱子': 'Pillar', '屋顶': 'Roof',
    '地板': 'Floor', '地基': 'Base', '栏杆': 'Railing', '装饰品': 'Decor', '墙': 'Wall', '门': 'Door',
    '放置': 'Place', ' [点击] ': ' [Click] ', '删除': 'Delete', '旋转': 'Rotate', '放置/选择': 'Place/Select',
    '旋转放置物体': 'Rotate Object', '在指定位置种植': 'Plant Here', '种植菜单': 'Planting', '收获': 'Harvest',
    '浇水': 'Water', '销毁': 'Destroy', '放置培育栏': 'Place Pen', '退出种植模式': 'Exit Planting',
    '进行一次五维加点': 'Allocate Stats', '最大灵气储存量': 'Max Qi Capacity', '先天': 'Innate', '后天': 'Acquired',
    '传送点': 'Teleport Point', '陌生人': 'Stranger', '丹田': 'Dantian', '版本号': 'Version', '彧中': 'Yuzhong',
})
json.dump(out, open(os.path.join(root, 'data', 'affichage_complements.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(points), 'points/méridiens,', len(out), 'compléments ; ex.', {k: out[k] for k in list(points)[:6]})
