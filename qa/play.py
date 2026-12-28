from pathlib import Path
import sys,json
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
qa=root/'qa'; logs=[];external=[];route=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(channel='chrome',headless=True,args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--disable-background-timer-throttling'])
 page=browser.new_page(viewport={'width':1440,'height':900})
 page.context.set_offline(True)
 page.on('pageerror',lambda e:(logs.append(str(e)),print(e,flush=True)))
 page.on('console',lambda c:print(c.type,c.text[:200],flush=True) if c.type in ('warning','error') else None)
 page.on('request',lambda r:external.append(r.url) if r.url.startswith('http') else None)
 page.goto((root/'dist'/'石院漫游-双人设试玩.html').as_uri()+'?capture=1')
 ev=page.evaluate
 page.wait_for_function("window.sjReady===true || document.querySelector('#load').textContent.includes('无法')",timeout=90000)
 assert ev('window.sjReady===true')
 state=lambda:ev("walk.state()")
 def shot(n):
  page.wait_for_timeout(220)
  page.screenshot(path=qa/(n+'.jpg'),quality=94)
 print(state(),ev("walk.inspect()"),flush=True)
 shot('journey')
 key=page.keyboard.press
 key('f');page.wait_for_timeout(520);shot('photo')
 page.click('#zoomW');shot('face')
 with page.expect_download() as promise:page.click('#shoot')
 promise.value.save_as(qa/'snapshot.png')
 assert (qa/'snapshot.png').stat().st_size>18000
 page.click('#flipW');shot('male-face')
 page.click('#zoomW');page.wait_for_timeout(380);shot('male-photo')
 page.click('#flipW');key('f');page.wait_for_timeout(400)
 key('b');shot('bike');key('v');shot('handlebars');key('v');key('b')
 if '--quick' in sys.argv:sys.exit(0)
 key('c');key('Digit5');shot('library')
 assert state()['player']==1
 key('v');key('w');page.keyboard.down('w');page.wait_for_timeout(340);page.keyboard.up('w')
 assert state()['first'] and state()['pos'][0]<-93.01
 key('v');key('Space');page.wait_for_timeout(180);assert not state()['grounded']
 ev('walk.tick(2)');assert state()['grounded']
 key('n');shot('northplay');assert state()['site']=='n'
 page.click('#mapW');assert not state()['active'];page.click('#enterWalk');assert state()['active']
 page.click('#lightW');shot('nightplay');page.click('#lightW');
 page.set_viewport_size({'width':390,'height':844});shot('mobileplay')
 page.set_viewport_size({'width':1440,'height':900})
 ev("atlas.freeze()")
 for i in range(12):
  ev(f'walk.gotoIndex({i})')
  page.keyboard.down('w')
  s=ev("""()=>{for(let i=0;i<250;i++){walk.tick(.10);if(walk.state().near)break}return walk.state()}""")
  print(i,s['near'] if 'near' in s else 'BLOCKED',s['pos'],flush=True)
  route.append(s)
  page.keyboard.up('w');key('e')
 print(state(),flush=True)
 report=dict(logs=logs,external=external,route=route,checks=state()['checks'])
 (qa/'play.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')
 page.reload();page.wait_for_function("window.sjReady",timeout=90000)
 assert len(state()['checks'])==12 and not logs and not external
 browser.close()
