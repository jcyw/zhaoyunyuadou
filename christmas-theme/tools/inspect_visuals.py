import json, pathlib, re

inv = json.loads(pathlib.Path("christmas-theme/tools/asset-inventory.json").read_text(encoding="utf8"))
print("=== Key Single Images ===")
for im in inv["singleImages"]:
    if any(k in im["path"] for k in ["loading/", "mainUI/", "matchUI/", "battleUI/", "icon/"]):
        print(f"  {im['path']}  {im['width']}x{im['height']}")

print("\n=== Music ===")
for m in inv["music"]:
    print(f"  {m['path']}  {m['bytes']} bytes")

print("\n=== Scene Skin References ===")
for scene in ["LoadScene.ls", "MainScene.ls", "MatchScene.ls", "BattleScene.ls"]:
    raw = (pathlib.Path("apk-analysis/decoded/scene") / scene).read_text(encoding="utf8")
    skins = sorted(set(re.findall(r'"skin"\s*:\s*"([^"]+)"', raw)))
    print(f"\n[{scene}] ({len(skins)} skins)")
    for s in skins:
        print("  ", s)
