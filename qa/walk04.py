from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
root=Path(__file__).resolve().parents[1]
qa=root/'qa'
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True,args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--disable-background-timer-throttling'])
 p=b.new_page(viewport=dict(width=1230,height=800));p.set_default_timeout(13000)
 errors=[]
 p.on('pageerror',lambda err:(print(err,flush=True),errors.append(str(err))))
 p.on('console',lambda c: (print(c.text[:680],flush=True),errors.append(c.text[:200])) if c.type=='error' else None)
 def shot(s):
  p.wait_for_timeout(2880 if s in ('gate','class') else 390)
  p.screenshot(path=qa/('walk-test-'+s+'.jpg'),quality=94)
 p.goto((root/'dist'/'石院漫游-双人设试玩.html').as_uri())
 p.wait_for_function('window.sjReady===true',timeout=90000)
 shot('welcome');p.click('[data-student="1"]');p.fill('#nickname','小林');p.check('#eyes');p.click('#beginTrip')
 shot('gate')
 assert p.evaluate("JSON.parse(localStorage.getItem('sjzc-paper-v2')).nickname==='小林'")
 key=p.keyboard.press
 key('g');key('v');key('b');shot('wide')
 key('t');shot('map');assert p.is_visible('#birdMap')
 p.click('#wNorth');shot('mapn')
 bb=p.locator('#birdMap').bounding_box();p.mouse.click(bb['x']+bb['width']*.31,bb['y']+bb['height']*.48);p.wait_for_timeout(300)
 assert not p.is_visible('#warp') and p.inner_text('#areaW')=='北校区'
 key('r');assert p.inner_text('#areaW')=='南校区'
 key('g');key('5');shot('library');key('4');shot('class');key('n');key('2');shot('north')
 key('r');p.set_viewport_size(dict(width=390,height=844));shot('mobile');p.reload();p.wait_for_function('window.sjReady===true',timeout=90000);shot('startM')
 assert not errors,errors
 b.close()
 print('PASS arrival, name, camera, cycle, map, respawn, south/north, mobile')
