import sys, os, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from locres import read_locres
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(root, 'extract', 'pak0', 'X_Game', 'Content', 'Localization', 'Game')
zh = read_locres(os.path.join(src, 'en', 'Game.locres')).as_dict()
en = read_locres(os.path.join(src, 'en-US', 'Game.locres')).as_dict()
pairs = collections.defaultdict(collections.Counter)
for k, t in zh.items(): pairs[t.strip()][en.get(k, '').strip()] += 1
def show(title, rx, maxlen=8, limit=60):
    print('==', title)
    hits = sorted((t for t in pairs if re.fullmatch(rx, t) and len(t) <= maxlen), key=lambda t: (len(t), t))
    for t in hits[:limit]: print(f'  {t} -> {pairs[t].most_common(1)[0][0]}')
show('royaumes', r'[\u4e00-\u9fff]{2,3}(期|境)')
show('sectes', r'[\u4e00-\u9fff]{1,4}(宗|门|派|谷|宫|阁)')
show('stats/attributs', r'(气血|灵力|攻击|防御|速度|暴击|闪避|神识|悟性|根骨|体质|身法|灵根|寿元|修为|道心|心境|神魂|力量|敏捷|体魄|元神)', 4)
show('menus courts', r'(背包|储物袋|人物|角色|功法|技能|任务|地图|存档|设置|返回|保存|确定|取消|确认|关闭|退出|继续|装备|卸下|使用|丢弃|出售|购买|炼丹|炼器|铸造|突破|修炼|闭关|传送|交谈|赠送|切磋|拜师)', 4)
