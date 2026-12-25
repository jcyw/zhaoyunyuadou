from pathlib import Path
import hashlib, json
root = Path(__file__).resolve().parents[1]
out = Path(__file__).resolve().parent
source = root / 'apk-analysis/decoded/js/bundle.js'
text = source.read_text(encoding='utf8')
patches = [
 ('local-ad-completion', 'Dn(t,s){t&&t()}Tn(t){}share(t,s){t&&t()}', 'Dn(t,s){t&&t()}Tn(t){t&&t()}share(t,s){t&&t()}'),
 ('offline-request', 'request(s,i,h,e="get",a=t.Oa){const n=new Laya.HttpRequest;let r=["Content-Type","application/json","authentication",this.authentication];n.http.timeout=a,n.send(this.url+s,i,e,"json",r),n.once(Laya.Event.COMPLETE,this,()=>{const t=n.data;h.success&&h.success(t)}),n.once(Laya.Event.ERROR,this,t=>{h.fail&&h.fail(t)})}', 'request(s,i,h,e="get",a=t.Oa){console.warn("[offline-request]",s);window.offlineRequests.push({path:s,method:e});h&&h.fail&&h.fail("External service disabled in original-logic-probe")}'),
 ('desktop-platform', 'Laya.Browser.onTTMiniGame?this.plat=new et:Laya.Browser.onWXMiniGame?this.plat=new nt:Laya.Browser.onAndroid?($.Instance,this.plat=new V):this.plat=new j,this.plat.init()', 'this.plat=new j,this.plat.init()')
]
report = {'sourceSHA256':hashlib.sha256(source.read_bytes()).hexdigest(), 'patches':[]}
for name, old, new in patches:
 count=text.count(old)
 if count != 1: raise RuntimeError(f'{name}: expected 1 match, got {count}')
 report['patches'].append({'name':name,'matches':count,'old':old,'new':new})
 text=text.replace(old,new)
bridge = (out/'gm-bridge.js').read_text(encoding='utf8')
if not text.endswith('})();'): raise RuntimeError('GM bridge: unexpected bundle end')
text = text[:-5] + ';\n' + bridge + '\n})();'
report['gmBridgeSHA256'] = hashlib.sha256(bridge.encode('utf8')).hexdigest()
(out/'bundle.offline.js').write_text(text,encoding='utf8')
report['outputSHA256']=hashlib.sha256((out/'bundle.offline.js').read_bytes()).hexdigest()
startup_source = root / 'apk-analysis/decoded/js/index.js'
startup = startup_source.read_text(encoding='utf8')
old_resolution = '"scaleMode":"fixedwidth","screenMode":"none","alignV":"top","alignH":"left"'
new_resolution = '"scaleMode":"showall","screenMode":"none","alignV":"middle","alignH":"center"'
if startup.count(old_resolution) != 1:
 raise RuntimeError('startup-resolution: expected 1 match')
startup = startup.replace(old_resolution, new_resolution)
(out/'startup.offline.js').write_text(startup, encoding='utf8')
report['startup'] = {'sourceSHA256':hashlib.sha256(startup_source.read_bytes()).hexdigest(), 'outputSHA256':hashlib.sha256((out/'startup.offline.js').read_bytes()).hexdigest(), 'matches':1, 'old':old_resolution, 'new':new_resolution}
(out/'patches.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')

theme_root = root / 'christmas-theme'
theme_ignored_top = {'tools', 'work', 'README.md'}
theme_files = {}
if theme_root.exists():
 for p in sorted(theme_root.rglob('*')):
  if not p.is_file():
   continue
  rel = p.relative_to(theme_root).as_posix()
  top = rel.split('/', 1)[0]
  if top in theme_ignored_top or p.name.startswith('.'):
   continue
  theme_files[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
manifest_obj = {'theme': 'christmas-eve-gift-defense', 'count': len(theme_files), 'files': theme_files}
(out/'christmas-manifest.json').write_text(json.dumps(manifest_obj, ensure_ascii=False, indent=2), encoding='utf8')
manifest_js = 'window.__CHRISTMAS_MANIFEST__ = ' + json.dumps(manifest_obj, ensure_ascii=False) + ';\n'
(out/'christmas-manifest.js').write_text(manifest_js, encoding='utf8')
bundle_ver = report['outputSHA256'][:8]
manifest_ver = hashlib.sha256(manifest_js.encode('utf8')).hexdigest()[:8]
overlay_ver = hashlib.sha256((out/'christmas-overlay.js').read_bytes()).hexdigest()[:8]
index_path = out / 'index.html'
index_html = index_path.read_text(encoding='utf8')
import re
index_html = re.sub(r'bundle\.offline\.js(\?v=[0-9a-zA-Z_-]+)?', f'bundle.offline.js?v={bundle_ver}', index_html)
index_html = re.sub(r'christmas-manifest\.js(\?v=[0-9a-f]+)?', f'christmas-manifest.js?v={manifest_ver}', index_html)
index_html = re.sub(r'christmas-overlay\.js(\?v=[0-9a-f]+)?', f'christmas-overlay.js?v={overlay_ver}', index_html)
index_path.write_text(index_html, encoding='utf8')
print(json.dumps({'patches':len(patches),'sourceSHA256':report['sourceSHA256'],'themeOverrides':len(theme_files),'bundleVer':bundle_ver,'manifestVer':manifest_ver,'overlayVer':overlay_ver}))
