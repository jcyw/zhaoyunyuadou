from pathlib import Path
from playwright.sync_api import sync_playwright
import json
out=Path(__file__).parent
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':1440,'height':1000}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto('http://127.0.0.1:4178/original-logic-probe/')
 page.wait_for_timeout(15000)
 # original design coordinates mapped into the centered canvas
 scale=1000/1386;left=(1440-640*scale)/2
 page.mouse.click(left+465*scale,1286*scale)
 page.wait_for_function("document.querySelectorAll('#gm-actions button').length>=7",timeout=30000)
 initial=page.evaluate('localGM.info()')
 page.get_by_role('button',name='金币 +1000',exact=True).click()
 assert page.evaluate('localGM.info().gold')==initial['gold']+1000
 page.get_by_role('button',name='解锁第3天背包',exact=True).click()
 assert page.evaluate('localGM.info().unlocked')
 page.get_by_role('button',name='所有装备各一套碎片',exact=True).click()
 assert '操作失败' not in page.locator('.gm-status').inner_text()
 page.locator('#gm-slots select').nth(0).select_option(index=1)
 page.get_by_role('button',name='保存道具配置（下局生效）',exact=True).click()
 assert page.evaluate('localGM.info().slots.active[0].type') is not None
 page.reload();page.wait_for_function('window.localGM?.ready()');page.wait_for_timeout(2000)
 assert page.evaluate('localGM.info().unlocked')
 assert page.evaluate('localGM.info().slots.active[0].type') is not None
 page.screenshot(path=str(out/'gm-desktop.png'))
 page.mouse.click(left+320*scale,980*scale)
 page.wait_for_timeout(6000)
 assert page.evaluate("(()=>{function has(n){return n.constructor.name==='Kr'||Array.from({length:n.numChildren},(_,i)=>n.getChildAt(i)).some(has)}return has(Laya.stage)})()"), 'Battle scene not entered'
 assert page.evaluate('localGM.info().slots.active[0].type') is not None
 assert page.evaluate('localGM.runtimeProps().includes(localGM.info().slots.active[0].type)'), 'Saved prop missing from battle runtime'
 page.on('dialog',lambda d:d.accept())
 page.get_by_role('button',name='清除全部道具',exact=True).click()
 page.wait_for_timeout(4000)
 page.wait_for_function('window.localGM?.ready()')
 assert page.evaluate('localGM.info().slots.active.every(p=>p.type===null)')
 page.locator('#gm-prop-picker').select_option('17')
 page.get_by_role('button',name='添加所选道具',exact=True).click()
 assert page.evaluate('localGM.info().slots.passive.some(p=>p.type===17)')
 page.mouse.click(left+320*scale,980*scale);page.wait_for_timeout(6000)
 assert page.evaluate('localGM.runtimeProps().includes(17)'), 'Passive not created'
 page.screenshot(path=str(out/'gm-battle.png'))
 page.locator('#gm-prop-picker').select_option('17')
 page.get_by_role('button',name='删除所选道具',exact=True).click();page.wait_for_timeout(4000)
 page.wait_for_function('window.localGM?.ready()')
 assert not page.evaluate('localGM.info().slots.passive.some(p=>p.type===17)')
 page.get_by_role('button',name='清档（重新开始）',exact=True).click();page.wait_for_timeout(4000)
 assert page.evaluate("localStorage.getItem('localGM.resetBackup')!==null")
 # fresh profile may be awaiting privacy consent
 page.mouse.click(left+465*scale,1286*scale);page.wait_for_function('window.localGM?.ready()')
 assert page.evaluate('localGM.info().gold')==0
 page.get_by_role('button',name='恢复清档前存档',exact=True).click();page.wait_for_timeout(4000)
 page.wait_for_function('window.localGM?.ready()')
 assert page.evaluate('localGM.info().gold')==initial['gold']+1000
 page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(500)
 assert not page.locator('#gm-panel').is_visible()
 page.get_by_role('button',name='GM 调试',exact=True).click();assert page.locator('#gm-panel').is_visible()
 page.screenshot(path=str(out/'gm-mobile.png'))
 assert not errors,errors
 (out/'gm-result.json').write_text(json.dumps({'ok':True,'errors':errors,'checks':['gold','unlock','fragments','slots','reload','battle-runtime-active','battle-runtime-passive','add-prop','remove-prop','clear-props','reset-profile','restore-reset-backup','responsive']},ensure_ascii=False),encoding='utf8')
 b.close()
 print('GM checks passed')
