from pathlib import Path
import json,time
from playwright.sync_api import sync_playwright
OUT=Path(__file__).resolve().parent
started=time.time()
report={'ok':False,'stages':{},'console':[],'errors':[],'blocked':[],'httpFailures':[]}
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=browser.new_page(viewport={'width':640,'height':1386},user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36')
 page.on('console',lambda m:report['console'].append({'type':m.type,'text':m.text}))
 page.on('pageerror',lambda e:report['errors'].append(str(e)))
 page.on('response',lambda r:report['httpFailures'].append({'url':r.url,'status':r.status}) if r.status>=400 else None)
 def route(r):
  if r.request.url.startswith('http://127.0.0.1:4178/'):r.continue_()
  else:report['blocked'].append(r.request.url);r.abort()
 page.route('**/*',route)
 def state():
  return page.evaluate('''() => {let nodes=[];function walk(n,path){let pt=n.localToGlobal(new Laya.Point(0,0));nodes.push({path,name:n.name,type:n.constructor.name,text:typeof n.text==='string'?n.text:null,visible:n.visible,x:pt.x,y:pt.y,width:n.width,height:n.height});for(let i=0;i<n.numChildren;i++)walk(n.getChildAt(i),path+'/'+i)}walk(Laya.stage,'stage');return {nodes,storage:{...localStorage},offlineRequests:window.offlineRequests,probeErrors:window.probeErrors}}''')
 def save(name):
  report['stages'][name]=state();page.screenshot(path=str(OUT/f'lifecycle-{name}.png'));flush()
 def flush():
  report['elapsedSeconds']=round(time.time()-started,2)
  (OUT/'lifecycle-result.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 def click_node(name):
  matches=[n for n in state()['nodes'] if n['name']==name and n['visible']]
  assert len(matches)==1, f'Expected unique visible {name}, got {len(matches)}'
  n=matches[0];page.mouse.click(n['x']+n['width']/2,n['y']+n['height']/2)
 def scene(kind):
  page.wait_for_function("kind=>{if(typeof Laya==='undefined'||!Laya.stage)return false;function has(n){return n.constructor.name===kind||Array.from({length:n.numChildren},(_,i)=>n.getChildAt(i)).some(has)}return has(Laya.stage)}",arg=kind,timeout=30000)
 try:
  page.goto('http://127.0.0.1:4178/original-logic-probe/')
  page.wait_for_timeout(15000);page.mouse.click(465,1286);scene('fo');save('main')
  page.mouse.click(320,980);scene('Kr');page.wait_for_timeout(1500)
  page.mouse.click(320,1210);page.wait_for_timeout(2000)
  page.mouse.move(320,1090);page.mouse.down();page.mouse.move(200,800,steps=20);page.mouse.up()
  page.wait_for_timeout(4000);save('deployed')
  for seconds in range(15,301,15):
   page.wait_for_timeout(15000)
   s=state();report['stages'][f'observe-{seconds}']=s;flush()
   print(json.dumps({'seconds':seconds,'texts':[n['text'] for n in s['nodes'] if n['text']],'nodes':len(s['nodes'])},ensure_ascii=False),flush=True)
   if any(n['text'] and any(t in n['text'] for t in ['失败','胜利','再来','继续挑战']) for n in s['nodes']):
    save('settlement');break
  else:raise AssertionError('Natural settlement not reached within 300 seconds')
  settlement=report['stages']['settlement']
  profile=lambda s:json.loads(s['storage']['playerData'])
  initial=profile(report['stages']['main']);lost=profile(settlement)
  assert lost['_lose']==initial['_lose']+1 and lost['_win']==initial['_win'], 'Expected natural loss'
  assert any(n['name']=='loseBg' and n['visible'] for n in settlement['nodes']), 'Loss background not visible'
  page.wait_for_timeout(2000)
  page.mouse.click(320,1180);scene('fo');page.wait_for_timeout(1500);save('claimed')
  claimed=profile(report['stages']['claimed'])
  assert claimed['_gold']==initial['_gold']+5, 'Normal loss reward should add 5 gold'
  page.reload();scene('fo');page.wait_for_timeout(1000);save('refreshed')
  restored=profile(report['stages']['refreshed'])
  fields=['_gold','_lose','_win','_stamina','_curStar','_registerTime']
  assert all(restored[k]==claimed[k] for k in fields), 'Reload did not restore profile'
  page.mouse.click(320,980);scene('Kr');page.wait_for_timeout(1500);save('restarted')
  restarted_nodes=report['stages']['restarted']['nodes']
  assert any(n['name']=='goldNum' and n['text']=='20' for n in restarted_nodes), 'New battle gold not reset'
  assert any(n['name']=='round' and n['text']=='第1波' for n in restarted_nodes), 'New battle round not reset'
  restarted=profile(report['stages']['restarted'])
  assert restarted['_stamina']==restored['_stamina']-(initial['_stamina']-lost['_stamina']), 'Restart stamina charge mismatch'
  page.mouse.click(50,60);page.wait_for_timeout(1000);save('paused')
  click_node('noBtn');page.wait_for_timeout(800);save('resumed')
  assert not any(n['text']=='暂停' and n['visible'] for n in report['stages']['resumed']['nodes']), 'Pause dialog did not close'
  page.mouse.click(50,60);page.wait_for_timeout(500);click_node('yesBtn')
  scene('so');page.wait_for_timeout(2000);save('surrendered')
  surrendered=profile(report['stages']['surrendered'])
  assert surrendered['_lose']==restored['_lose']+1, 'Surrender not recorded as loss'
  assert any(n['text']=='关闭' for n in report['stages']['surrendered']['nodes']), 'Early surrender should show Close'
  click_node('getBtn');scene('fo');page.wait_for_timeout(1000);save('returned')
  assert profile(report['stages']['returned'])['_gold']==claimed['_gold'], 'Early surrender unexpectedly added gold'
  report['checks']={'naturalLoss':True,'normalReward':5,'reloadFields':fields,'restartStaminaCharge':initial['_stamina']-lost['_stamina'],'pauseResume':True,'surrenderClose':True}
  assert not report['errors'] and not report['blocked'] and not report['httpFailures'], 'Unexpected browser or network failures'
  assert all(not s['probeErrors'] for s in report['stages'].values()), 'Unhandled page errors'
  report['ok']=True
 except Exception as exc:
  report['exception']=str(exc)
  page.screenshot(path=str(OUT/'lifecycle-failure.png'))
  raise
 finally:
  flush();browser.close()
