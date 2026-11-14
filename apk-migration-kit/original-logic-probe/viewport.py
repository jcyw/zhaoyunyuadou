from pathlib import Path
import json,time
from playwright.sync_api import sync_playwright
OUT=Path(__file__).resolve().parent
report={'ok':False,'cases':[]};started=time.time()
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 try:
  for width,height in [(640,1386),(1432,909),(390,844)]:
   case={'viewport':[width,height],'errors':[],'blocked':[],'httpFailures':[],'states':{},'console':[]};report['cases'].append(case)
   page=browser.new_page(viewport={'width':width,'height':height})
   page.on('console',lambda m:case['console'].append(m.text))
   page.on('pageerror',lambda e:case['errors'].append(str(e)))
   page.on('response',lambda r:case['httpFailures'].append(r.url) if r.status>=400 else None)
   def route(r):
    if r.request.url.startswith('http://127.0.0.1:4178/'):r.continue_()
    else:case['blocked'].append(r.request.url);r.abort()
   page.route('**/*',route)
   def state():
    return page.evaluate('''()=>{let nodes=[];function walk(n,shown){shown=shown&&n.visible;let p=n.localToGlobal(new Laya.Point(0,0));nodes.push({name:n.name,type:n.constructor.name,text:typeof n.text==='string'?n.text:null,shown,x:p.x,y:p.y,width:n.width,height:n.height});for(let i=0;i<n.numChildren;i++)walk(n.getChildAt(i),shown)}walk(Laya.stage,true);let c=Laya.Render.canvas.getBoundingClientRect();return {nodes,canvas:{x:c.x,y:c.y,width:c.width,height:c.height},stage:{width:Laya.stage.width,height:Laya.stage.height,scaleMode:Laya.stage.scaleMode},probeErrors:window.probeErrors}}''')
   def save(name):
    s=state();case['states'][name]=s
    c=s['canvas'];assert c['x']>=-1 and c['y']>=-1 and c['x']+c['width']<=width+1 and c['y']+c['height']<=height+1
    assert s['stage']=={'width':640,'height':1386,'scaleMode':'showall'},s['stage']
    if name in ['stamina','settings']:
     required=['xBtn','adBtn'] if name=='stamina' else ['closeBtn','privacyBtn','userBtn']
     for key in required:
      ns=[n for n in s['nodes'] if n['name']==key and n['shown']];assert len(ns)==1,(name,key)
      n=ns[0];assert n['x']>=0 and n['y']>=0 and n['x']+n['width']<=640 and n['y']+n['height']<=1386,(key,n)
    page.screenshot(path=str(OUT/f'viewport-{width}x{height}-{name}.png'))
   def click_xy(x,y):
    c=state()['canvas'];page.mouse.click(c['x']+x*c['width']/640,c['y']+y*c['height']/1386)
   def click(name):
    ns=[n for n in state()['nodes'] if n['name']==name and n['shown']];assert len(ns)==1,(name,ns)
    n=ns[0];click_xy(n['x']+n['width']/2,n['y']+n['height']/2)
   def scene(kind):
    page.wait_for_function("kind=>{if(typeof Laya==='undefined'||!Laya.stage)return false;function has(n){return n.constructor.name===kind||Array.from({length:n.numChildren},(_,i)=>n.getChildAt(i)).some(has)}return has(Laya.stage)}",arg=kind,timeout=30000)
   page.goto('http://127.0.0.1:4178/original-logic-probe/');page.wait_for_timeout(15000)
   click('yesBtn');scene('fo');page.wait_for_timeout(700);save('main')
   click('addStaminaBtn');page.wait_for_timeout(700);save('stamina')
   print(json.dumps({'viewport':[width,height],'dialogNodes':[n for n in state()['nodes'] if n['shown'] and ('Btn' in n['name'] or n['text'])]},ensure_ascii=False),flush=True)
   if width==1432:
    click('xBtn');page.wait_for_timeout(500);click('settingBtn');page.wait_for_timeout(500);save('settings')
    click('closeBtn');page.wait_for_timeout(500);click('playBtn');scene('Kr');page.wait_for_timeout(1500);save('battle')
    click_xy(320,1210);page.wait_for_timeout(2000);save('recruit')
    c=state()['canvas'];page.mouse.move(c['x']+320*c['width']/640,c['y']+1090*c['height']/1386);page.mouse.down();page.mouse.move(c['x']+200*c['width']/640,c['y']+800*c['height']/1386,steps=20);page.mouse.up();page.wait_for_timeout(2500);save('deployed')
    assert any(n['name']=='goldNum' and n['text']=='10' for n in case['states']['recruit']['nodes']), 'Recruit click missed'
    assert any('放置指引结束，开始出怪' in text for text in case['console']), 'Deployment input missed'
    page.set_viewport_size({'width':390,'height':844});width,height=390,844;page.wait_for_timeout(1000);save('resized-portrait')
   assert all(not s['probeErrors'] for s in case['states'].values())
   assert not case['errors'] and not case['blocked'] and not case['httpFailures']
   page.close()
  report['ok']=True
 except Exception as e:
  report['exception']=str(e)
  page.screenshot(path=str(OUT/'viewport-failure.png'))
  raise
 finally:
  report['elapsedSeconds']=round(time.time()-started,2)
  (OUT/'viewport-result.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
  browser.close()
