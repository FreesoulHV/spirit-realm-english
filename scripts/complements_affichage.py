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
ELEMENTS = list(zip('金木水火土风雷冰', 'Metal Wood Water Fire Earth Wind Thunder Ice'.split()))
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
    elif p in ('任脉', '督脉', '冲脉', '带脉', '阴跷脉', '阳跷脉', '阴维脉', '阳维脉'):   # les 8 vaisseaux ; 急脉, 申脉 sont des points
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
    # caractéristiques de technique (T_GF_Type_Tags), sinon rendues en pinyin (« Yuancheng » pour 远程, 09/12)
    '远程': 'Ranged', '近战': 'Melee', '位移': 'Movement', '剑术': 'Swordplay', '变体': 'Variant', '变身': 'Transform',
    '召唤': 'Summon', '可成长': 'Scaling', '多弹道': 'Multi-shot', '子功法': 'Sub-technique', '恢复': 'Healing',
    '指向性': 'Targeted', '溅射': 'Splash', '组合技': 'Combo', '邪功': 'Heretic Art', '长按': 'Hold',
    # panneau d'une plante (BP_Plant*)
    '水量': 'Water', '生长值': 'Growth', '肥料': 'Fertilizer', '灵植产出': 'Yield', '用水量': 'Water Use', '肥料消耗': 'Fertilizer Use', '灵植衰败时间': 'Decays In',
    # secrets royaumes : noms courts (« Secret Realm·Tian Leiyu »), portails et monstres, sinon en pinyin (09/12)
    '鎏金谷': 'Gilded Valley', '青帝谷': 'Azure Emperor Valley', '玄冥渊': 'Xuanming Abyss', '焚天境': 'Skyburn Realm',
    '后土墟': 'Houtu Ruins', '风鸣岭': 'Windsong Ridge', '天雷狱': 'Heavenly Thunder Prison', '玄冰域': 'Mystic Ice Domain',
    '秘境·青灵幽境': 'Secret Realm: Azure Spirit Haven', '秘境·龙祖大战遗址': 'Secret Realm: Dragon Ancestor Battlefield',
    '玄雷蛟龙': 'Mystic Thunder Jiao', '玄冥蛟龙': 'Xuanming Jiao', '玄晶蛟龙': 'Mystic Crystal Jiao', '青幽蛟龙': 'Azure Nether Jiao',
    '风灵蛟龙': 'Wind Spirit Jiao', '影魔龙': 'Shadow Fiend Dragon', '赤焰魔龙': 'Crimson Flame Dragon', '冰霜巨龙': 'Frost Dragon',
    '化形·恶契': 'Incarnate: Dark Pact', '化形·炎魔': 'Incarnate: Flame Fiend', '双生·吞': 'Twinborn: Devour', '双生·雷焰': 'Twinborn: Thunderflame',
    '复手亡魂': 'Grasping Wraith', '冥渊水妖': 'Abyss Water Fiend', '冰原巨鹿将': 'Tundra Elk General', '冰蜘': 'Ice Spider',
    '极冰古蜘': 'Ancient Frost Spider', '小蜘蛛': 'Spiderling', '蛛魇': 'Spider Nightmare', '小妖灵': 'Lesser Demon Spirit',
    '萤火妖灵': 'Firefly Demon Spirit', '玄水魔灵': 'Mystic Water Fiend', '玄岩石灵': 'Mystic Rock Golem', '石傀': 'Stone Puppet',
    '岩符土獠': 'Runestone Earth Fang', '磐垣土獠': 'Bulwark Earth Fang', '玄獠': 'Mystic Fang', '巨石炎魔': 'Boulder Flame Fiend',
    '焰魔': 'Flame Fiend', '熔岩爪': 'Lava Claw', '熔岩蝙蝠': 'Lava Bat', '暗石飞猎': 'Darkstone Raptor', '烬翎': 'Ember Plume',
    '赤嵴': 'Crimson Ridge', '炎墟': 'Flame Ruins', '荆棘甲兽': 'Thornback Beast', '毒千棘': 'Thousand Venom Thorns',
    '幽冥鱼': 'Nether Fish', '掠浪锯牙鲨': 'Wave Raider Sawtooth Shark', '血潮狂噬鲨': 'Bloodtide Frenzy Shark',
    '金刚影噬鲨': 'Adamant Shadow Shark', '祖鲨': 'Ancestral Shark', '深海恐惧': 'Deep Sea Terror', '沉船魅影': 'Shipwreck Phantom',
    '渊鲵苍戈': 'Abyss Salamander Cangge', '渊海玄主·沧溟魔尊': 'Abyssal Sovereign: Demon Lord Cangming', '活体大炮': 'Living Cannon',
    '太初之灵': 'Primordial Spirit', '太初之蚀': 'Primordial Blight', '太初古塔': 'Taichu Tower', '终末守护': 'Final Guardian',
    '玄墨真人·残魂': 'Perfected Mystic Ink: Remnant Soul', '重岳尊者·残魂': 'Venerable Chongyue: Remnant Soul', '南疆兽王': 'Beast King',
    '风雷试炼': 'Wind and Thunder Trial', '乾坤试炼': 'Heaven and Earth Trial', '克敌试炼': 'Conquest Trial', '天地试炼': 'Cosmos Trial',
    '最终试炼': 'Final Trial', '远程攻击': 'Ranged Attack', '当前气血': 'Current HP', '离开此地': 'Leave',
    '鎏金谷秘境传送点': 'Gilded Valley Teleport',
    '土墟秘境传送点': 'Houtu Ruins Teleport',
    '焚天境秘境传送点': 'Skyburn Realm Teleport',
    '玄冥渊秘境传送点': 'Xuanming Abyss Teleport',
    '玄冰域秘境传送点': 'Mystic Ice Domain Teleport',
    '风鸣岭秘境传送点': 'Windsong Ridge Teleport',
    '天雷狱‌秘境传送点': 'Heavenly Thunder Prison Teleport',
    '青帝谷‌秘境传送点': 'Azure Emperor Valley Teleport',
    '登仙城拍卖师': 'Dengxian City Auctioneer', '神秘商人·天材地宝': 'Mysterious Merchant: Natural Treasures',
    # titre du Golden Core (nombre + « 转金丹 » collés à l'exécution ; mêmes noms que « Reach Four-Turn Golden Core »), sinon « Ling Zhuanjindan » (11/12)
    **{z + '转金丹': f'{n}-Turn Golden Core' for z, n in zip('零一二三四五六七八九', 'Zero One Two Three Four Five Six Seven Eight Nine'.split())},
    # bonus de trempe : le jeu coupe « 冰属性攻击+10，冰属性抗性+10 » et garde la virgule devant le second nom (11/12)
    **{f'，{z}属性抗性': f', {e} Resistance' for z, e in ELEMENTS}, **{f'{z}属性攻击#，{z}属性抗性#': f'{e} Attack #, {e} Resistance #' for z, e in ELEMENTS},
    # modèles à nombres (# = nombre ou mot anglais déjà traduit), lus par main.lua ligne par ligne (09/12)
    '#属性': '#', '提供#点本源灵气': 'Provides # Origin Qi', '提供#点神魂之力': 'Provides # Soul Power',
    '炼化修为需#个时辰': 'Refining Time: # shichen', '炼化修为提供#点修为': 'Refining Yield: # Cultivation',
    # noms d'affixes d'équipement (DefaultProgrammed.ini, WordName) : identifiants du jeu, traduits à l'affichage seulement (09/12)
    '七煞': 'Seven Fiends', '元始': 'Origin', '凌虚': 'Skyborne', '化影': 'Shadowshift', '化煞': 'Fiendbane', '大玄': 'Grand Mystery',
    '大衍': 'Great Expanse', '太元': 'Supreme Origin', '太初': 'Primordial', '守拙': 'Steadfast', '定影': 'Still Shadow', '定风': 'Windstill',
    '归藏': 'Return', '御风': 'Windrider', '战神': 'War God', '戮天': 'Heavenslayer', '拂云': 'Cloudsweep', '无妄': 'Unerring',
    '无形': 'Formless', '无涯': 'Boundless', '无畏': 'Fearless', '无量': 'Infinite', '星枢': 'Star Pivot', '朝元': 'Dawn',
    '枯荣': 'Wither and Bloom', '混元': 'Primal', '狂怒': 'Fury', '玄武': 'Black Tortoise', '玉虚': 'Jade Void', '玲珑': 'Exquisite',
    '璇玑': 'Armillary', '百灵': 'Hundred Spirits', '百炼': 'Tempered', '真武': 'True Martial', '神力': 'Divine Might', '神机': 'Ingenious',
    '离尘': 'Unworldly', '移星': 'Starshift', '空冥': 'Void', '素光': 'Pure Light', '紫微': 'Purple Star', '紫霄': 'Purple Sky',
    '纵横': 'Unbound', '荡魔': 'Demonbane', '菩提': 'Bodhi', '赤霄': 'Crimson Sky', '轩辕': 'Xuanyuan', '辟邪': 'Evilward',
    '金刚': 'Vajra', '金身': 'Golden Body', '金阙': 'Golden Gate', '霸者': 'Overlord', '须弥': 'Sumeru', '风火': 'Windfire',
    '飞燕': 'Swallow', '麒麟': 'Qilin', '黄泉': 'Yellow Springs', '属性': 'Attributes',
    # zones récentes de DT_AreaData (HUD de lieu), d'après le vocabulaire existant (09/12)
    '秘境·青鳞矿场入口': 'Secret Realm: Azurescale Mine Entrance', '黄泉村': 'Yellow Springs Village', '太初古塔': 'Taichu Tower',
    '太初古塔传送点': 'Taichu Tower Teleport', '秘境·古墓': 'Secret Realm: Ancient Tomb', '大泽山脉·凡人药田': 'Great Marsh Mountains: Mortal Herb Fields',
    '大泽山脉·皇宫': 'Great Marsh Mountains: Imperial Palace', '大泽山脉·黄泉村': 'Great Marsh Mountains: Yellow Springs Village',
    '秘境·南疆': 'Secret Realm: Southern Frontier', '秘境·松风涧': 'Secret Realm: Pinewind Ravine', '夜渡鬼市': 'Night Ferry Ghost Market',
    '秘境·华胥古国遗址': 'Secret Realm: Huaxu Ancient Ruins', '秘境·华胥古国遗址入口': 'Secret Realm: Huaxu Ancient Ruins Entrance',
    '秘境·应龙遗址': 'Secret Realm: Yinglong Ruins',
    '体质血脉技能': 'Bloodline Skill', '气血上限': 'Max HP', '灵力上限': 'Max Spiritual Power',
    '显示/隐藏性能数据': 'Show/Hide Performance Stats', '超采样跟帧生成设置': 'Upscaling & Frame Gen',
    '超采样基础分辨率·较高的值会大幅增加性能开销': 'Upscaling base resolution: higher is much heavier',
})
# « secret art » des Dao Seeds du Gilded Valley (Venerable Chongyue), hors locres, relevé en jeu le 11/12
out['地煞八玄录道种之一，使用后解锁该道种的凝练方法'] = 'A Dao Seed of the Eight Mysteries. Use it to learn how to refine it.'
for zh, en in ELEMENTS:
    out[f'地煞八玄录·{zh}煞道种秘录'] = f'Eight Mysteries: {en} Fiend Seed'
    out[f'地煞八玄录·{zh}煞道种秘录 #'] = f'Eight Mysteries: {en} Fiend Seed #'   # avec quantité (« x1 »)
# trempe Nascent Soul, ligne d'état sous « Pick a method » (11/12)
out['淬炼所需神魂之力不足'] = 'Not enough Soul Power'
out['未选择淬炼法'] = 'No method selected'
# HUD de lieu, entrée du royaume des ruines (12/12), même nom que « Secret Realm: Ancient Cultivator Ruins »
out['古修遗迹入口'] = 'Ancient Cultivator Ruins Entrance'
for k in [k for k in out if '‌' not in k and k in ('青帝谷', '天雷狱', '风鸣岭')]:   # variantes à espace de largeur nulle (données du jeu)
    out[k + '‌'] = out['‌' + k] = out[k]
json.dump(out, open(os.path.join(root, 'data', 'affichage_complements.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(points), 'points/méridiens,', len(out), 'compléments ; ex.', {k: out[k] for k in list(points)[:6]})
