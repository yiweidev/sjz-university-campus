from playwright.sync_api import sync_playwright
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True,args=['--enable-gpu','--use-angle=d3d11','--ignore-gpu-blocklist'])
 page=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True)
 page.context.set_offline(True)
 page.goto((root/'dist'/'石院漫游-双人设试玩.html').as_uri()+'?capture=1')
 page.wait_for_function("window.sjReady",timeout=90000)
 ev=lambda:page.evaluate('walk.state()')
 page.tap('#rideW')
 page.tap('#viewW')
 page.tap('#characterW')
 assert ev()['riding'] and ev()['first'] and ev()['player']==1
 pos=ev()['pos']
 rect=page.locator('#joy').bounding_box()
 cdp=page.context.new_cdp_session(page)
 for action in ['touchStart','touchEnd']:
  cdp.send('Input.dispatchTouchEvent',dict(type=action,touchPoints=[] if action=='touchEnd' else [dict(x=rect['x']+49,y=rect['y']+7,id=9)]))
  page.wait_for_timeout(620)
 assert ev()['pos'][0]<pos[0]-1
 page.tap('#book');page.tap('#newSite')
 assert ev()['site']=='n'
 page.tap('#photoW')
 page.screenshot(path=root/'qa/photo-touch.jpg')
 assert ev()['photo']
 page.tap('#endPhoto');page.tap('#mapW');assert not ev()['active']
 page.tap('#enterWalk');assert ev()['active']
 print('Touch passed',ev())
 b.close()
