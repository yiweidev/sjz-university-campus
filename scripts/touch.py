from pathlib import Path
from playwright.sync_api import sync_playwright
import json,math
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 browser=pw.chromium.launch(channel="chrome",headless=True,args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
 page=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
 page.context.set_offline(True)
 page.goto((root/'dist'/'石院漫游-双人设试玩.html').as_uri()+'?capture=1&map=1&map=1&map=1',wait_until='networkidle')
 page.wait_for_function('window.sjReady')
 ev=page.evaluate
 page.locator('button.tag',has_text='南校区图书馆').tap(timeout=8000);page.wait_for_timeout(1350)
 assert ev('atlas.state().selected')=='s_lib'
 page.locator('#layers').tap()
 assert not page.locator('#card').is_visible()
 assert ev("document.querySelector('#layer').getBoundingClientRect().right < document.querySelector('#side').getBoundingClientRect().left")
 page.locator('#layers').tap();assert page.locator('#card').is_visible()
 page.locator('#top').tap();page.wait_for_timeout(1200)
 for w,h in [(844,390),(390,844)]:
  page.set_viewport_size(dict(width=w,height=h));page.wait_for_timeout(350)
  state=ev("atlas.state()");assert state['eye'][1]/math.dist(state['eye'],state['target'])>.998
 ev('atlas.home("s");atlas.setLabels(false)')
 client=page.context.new_cdp_session(page)
 state=ev("atlas.state()")
 for k,d in [('touchStart',34),('touchMove',48),('touchMove',68),('touchMove',92),('touchEnd',0)]:
  points=[{'id':1,'x':195-d,'y':443},{'id':2,'x':195+d,'y':443}] if d else []
  client.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':points})
 page.wait_for_timeout(480)
 st=ev('atlas.state()');assert not st['selected'] and math.dist(st['eye'],st['target'])<math.dist(state['eye'],state['target'])*.9
 result=dict(tap='ok',pinch='ok',orientation='ok',layer_overlap=False,zoom=[math.dist(k['eye'],k['target']) for k in [state,st]])
 print(result)
 (root/'qa/touch.json').write_text(json.dumps(result,indent=2))
 browser.close()
