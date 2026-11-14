from pathlib import Path
import json
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
out=Path(__file__).resolve().parent
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=browser.new_page(viewport={'width':640,'height':1386},user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36')
 logs=[];errors=[];blocked=[];failed=[]
 page.on('console',lambda m:logs.append({'type':m.type,'text':m.text}))
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('response',lambda r:failed.append({'url':r.url,'status':r.status}) if r.status>=400 else None)
 def route(r):
  if not r.request.url.startswith('http://127.0.0.1:4178/'):
   blocked.append(r.request.url);r.abort()
  else:r.continue_()
 page.route('**/*',route)
 try:
  page.goto('http://127.0.0.1:4178/original-logic-probe/')
  page.wait_for_timeout(15000)
  def state():
   return page.evaluate('''() => {let result=[];function walk(n){result.push({name:n.name,type:n.constructor.name,text:typeof n.text==='string'?n.text:null,visible:n.visible,x:n.x,y:n.y,width:n.width,height:n.height});for(let i=0;i<n.numChildren;i++)walk(n.getChildAt(i));}walk(Laya.stage);return {nodes:result,offlineRequests:window.offlineRequests,probeErrors:window.probeErrors}}''')
  result=state()
  page.wait_for_timeout(1000)
  page.mouse.click(465,1286)
  page.wait_for_function("() => (()=>{function has(n){return n.constructor.name==='fo'||Array.from({length:n.numChildren},(_,i)=>n.getChildAt(i)).some(has)}return has(Laya.stage)})()",timeout=30000)
  result=state()
  snapshots={'main':result}
  assert any(n['type']=='fo' for n in result['nodes']), 'MainScene did not open'
  page.screenshot(path=str(out/'startup.png'))
  page.mouse.click(320,980)
  page.wait_for_function("() => (()=>{function has(n){return n.constructor.name==='Kr'||Array.from({length:n.numChildren},(_,i)=>n.getChildAt(i)).some(has)}return has(Laya.stage)})()",timeout=30000)
  page.wait_for_timeout(1500)
  result=state()
  snapshots['battle']=result
  assert any(n['type']=='Kr' for n in result['nodes']), 'BattleScene did not open'
  page.screenshot(path=str(out/'battle.png'))
  page.mouse.click(320,1210)
  page.wait_for_timeout(2000)
  result=state()
  snapshots['recruit']=result
  assert len(result['nodes']) > len(snapshots['battle']['nodes']), 'Recruit did not add runtime nodes'
  page.screenshot(path=str(out/'recruit.png'))
  page.mouse.move(320,1090)
  page.mouse.down()
  page.mouse.move(200,800,steps=20)
  page.mouse.up()
  page.wait_for_timeout(4000)
  result=state()
  page.screenshot(path=str(out/'deployed.png'))
  snapshots['deployed']=result
  assert any('放置指引结束，开始出怪' in x['text'] for x in logs), 'Deployment tutorial did not finish'
  assert not errors and not failed and not blocked and not result['probeErrors'], 'Browser errors or forbidden/failed requests occurred'
  (out/'startup-state.json').write_text(json.dumps(snapshots,ensure_ascii=False,indent=2),encoding='utf8')
  (out/'run-log.json').write_text(json.dumps({'console':logs,'errors':errors,'blocked':blocked,'httpFailures':failed},ensure_ascii=False,indent=2),encoding='utf8')
  print(json.dumps({'nodes':len(result['nodes']),'scenes':[x for x in result['nodes'] if x['type'] in ['co','fo','Kr']],'errors':errors,'blocked':blocked,'httpFailures':failed,'logs':logs[-15:]},ensure_ascii=False,indent=2))
 except Exception as exc:
  (out/'latest-run.json').write_text(json.dumps({'ok':False,'error':str(exc),'console':logs,'errors':errors,'blocked':blocked,'httpFailures':failed},ensure_ascii=False,indent=2),encoding='utf8')
  page.screenshot(path=str(out/'latest-failure.png'))
  raise
 else:
  (out/'latest-run.json').write_text(json.dumps({'ok':True,'console':logs,'errors':errors,'blocked':blocked,'httpFailures':failed},ensure_ascii=False,indent=2),encoding='utf8')
 finally:browser.close()
