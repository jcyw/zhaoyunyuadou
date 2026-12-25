import json, pathlib
from PIL import Image

ad = json.loads(pathlib.Path('apk-analysis/decoded/resources/anim/aDou/skeleton.json').read_text(encoding='utf8'))
for b in ad['bones']:
    if b['name'] in ('root', 'dou', 'mao'):
        print('BONE:', b)
slots = [s for s in ad['slots'] if s.get('attachment')]
print('ATTACHED SLOTS:', slots)

atlas = json.loads(pathlib.Path('apk-analysis/decoded/resources/img/gameObject/AutoAtlas.atlas').read_text(encoding='utf8'))
sheet = Image.open('apk-analysis/decoded/resources/img/gameObject/AutoAtlas.png').convert('RGBA')
for i in range(4):
    for key in [f'soldier/soldier_{i}.png', f'soldier/anim/soldier_{i}/skeleton-zhan_0.png']:
        if key in atlas['frames']:
            f = atlas['frames'][key]
            fr = f['frame']
            ss = f['sourceSize']
            sss = f.get('spriteSourceSize', {'x': 0, 'y': 0})
            crop = sheet.crop((fr['x'], fr['y'], fr['x'] + fr['w'], fr['y'] + fr['h']))
            canvas = Image.new('RGBA', (ss['w'], ss['h']), (0, 0, 0, 0))
            canvas.paste(crop, (sss.get('x', 0), sss.get('y', 0)))
            bb = canvas.getbbox()
            if bb:
                cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
                w, h = ss['w'], ss['h']
                print(f"{key:46s} canvas={w}x{h} ink={bb} ink_sz={bb[2]-bb[0]}x{bb[3]-bb[1]} center=({cx:.1f},{cy:.1f}) frame={fr['w']}x{fr['h']} sss=({sss.get('x',0)},{sss.get('y',0)})")
