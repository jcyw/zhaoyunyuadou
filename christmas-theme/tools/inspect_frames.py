import json, pathlib

for name in ['mainUI', 'map', 'battleUI']:
    p = pathlib.Path(f'apk-analysis/decoded/resources/img/{name}/AutoAtlas.atlas')
    d = json.loads(p.read_text(encoding='utf8'))
    print(f'=== {name} ({len(d["frames"])} frames) ===')
    for k, v in d['frames'].items():
        if name == 'map' or any(t in k for t in ['title', 'startGame', 'bag', 'btn2', 'btn3', 'gold.png', 'heart', 'floor']):
            fr = v['frame']
            ss = v['sourceSize']
            print(f"  {k}: frame={fr['w']}x{fr['h']} src={ss['w']}x{ss['h']}")

fonts_dir = pathlib.Path(r'C:\Windows\Fonts')
for cand in ['msyhbd.ttc', 'simhei.ttf', 'STHUPO.TTF', 'STLITI.TTF', 'simkai.ttf', 'msyh.ttc']:
    fp = fonts_dir / cand
    if fp.exists():
        print('FONT:', fp)
