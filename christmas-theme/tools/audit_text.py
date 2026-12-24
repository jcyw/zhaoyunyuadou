import json, pathlib, re

decoded = pathlib.Path('apk-analysis/decoded')
rank = json.loads((decoded / 'data/rank.json').read_text(encoding='utf8'))
print('=== rank.json ===', type(rank), len(rank))
for item in (rank[:5] if isinstance(rank, list) else list(rank.items())[:5]):
    print(' ', item)

bundle = (decoded / 'js/bundle.js').read_text(encoding='utf8')
print('\n=== bundle.js key occurrences ===')
for kw in ['"刀"', '"弓"', '"枪"', '"骑"', '赵云', '阿斗', '关羽', '张飞', '马超', '黄忠', '吕布', '董卓', '华雄', '张辽', '黄盖', '忠平', '关平', '巨鹿', '官渡', '赤壁', '长坂坡', '粮食', '金币', '体力', '征兵', '军士']:
    hits = [m.start() for m in re.finditer(re.escape(kw), bundle)]
    print(f'{kw}: {len(hits)} hits')
    for pos in hits[:3]:
        snippet = bundle[max(0, pos - 35):pos + 55].replace('\n', ' ')
        print('  ', snippet)

print('\n=== scene/dialog Chinese texts ===')
texts = []
for p in sorted(list((decoded / 'scene').glob('*.ls')) + list((decoded / 'dialog').glob('*.lh'))):
    raw = p.read_text(encoding='utf8', errors='ignore')
    for m in re.finditer(r'"text"\s*:\s*"([^"]+)"', raw):
        t = m.group(1)
        if any(ord(c) > 127 for c in t):
            texts.append((p.name, t))
seen = set()
for name, t in texts:
    if (name, t) not in seen:
        seen.add((name, t))
        print(f'  {name}: {t}')
