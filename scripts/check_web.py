import os,json,time,sys,shutil,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
out=root/'qa'; out.mkdir(exist_ok=True)
errors=[];external=[];log={}
with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
 f=Path(tmp)/'index.html';shutil.copyfile((root/'dist'/'石院漫游-双人设试玩.html'),f)
 b=p.chromium.launch(channel='chrome',headless=True,args=['--use-angle=d3d11','--enable-gpu','--disable-background-timer-throttling','--disable-renderer-backgrounding','--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
 try:
  page=b.new_page(viewport={'width':1440,'height':900},device_scale_factor=1)
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.on('console',lambda v: print(v.type,v.text[:500],flush=True) if v.type in ['error','warning'] else None)
  page.on('request',lambda r:external.append(r.url) if r.url.startswith('http') else None)
  page.context.set_offline(True); t=time.monotonic()
  page.goto(f.as_uri()+'?capture=1&map=1',wait_until='networkidle',timeout=60000)
  page.wait_for_function('window.sjReady===true',timeout=35000)
  ev=page.evaluate
  log['load_s']=round(time.monotonic()-t,2);log['GPU']=ev("""()=>{const g=document.querySelector('canvas').getContext('webgl2');return g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)}""")
  log['initial']=ev('atlas.state()');print(log,flush=True)
  def shot(name):
   page.screenshot(path=out/(name+'.png'),timeout=45000)
  ev('atlas.freeze()');shot('south')
  if '--quick' in sys.argv:sys.exit(0)
  ev('atlas.setNight(true);atlas.time(8)');shot('night')
  ev('atlas.setNight(false);atlas.home("n")');shot('north')
  ev('atlas.home("s",true)');shot('plan')
  for k in ['s_gate','s_lib','s_learn','s_study','s_sport','n_hall','n_lib']:
   ev('atlas.focus("'+k+'")');shot(k)
  ev('atlas.home("s");atlas.setLabels(false);atlas.time(6)')
  for n in (0,1):
   ev(f'atlas.setNight({n})');v=ev('atlas.state()')
   for j in range(3):
    e=v['eye'][:];e[2]+=1.1*j
    ev('(a)=>atlas.setPose(a[0],a[1])',[e,v['target']]);shot('shift%d%d'%(n,j))
   ev('atlas.home("s")')
  for sec in [5,17,29,41]:
   ev(f'atlas.time({sec})');shot(f'night{sec}')
  ev('atlas.setNight(false);atlas.setLabels(true);atlas.freeze(false)')
  def click(k):
   page.locator('#'+k).click(timeout=15000)
  click('n');assert ev('atlas.state().site')=='n'
  click('find');page.locator('#query').fill('南校区图书馆');page.locator('#hits button').first.click()
  page.wait_for_timeout(1350);assert ev('atlas.state().selected')=='s_lib'
  click('close');click('home');page.wait_for_timeout(1240)
  a=ev('atlas.state()');page.mouse.move(670,510);page.mouse.down();page.mouse.move(770,566,steps=8);page.mouse.up();page.mouse.wheel(0,-220);page.wait_for_timeout(500)
  assert a['eye']!=ev('atlas.state().eye')
  click('mode');assert ev('atlas.state().night');click('mode')
  click('layers');click('plants');click('plants');click('tagsbtn');click('tagsbtn');click('layers')
  click('play');page.wait_for_timeout(650);assert page.locator('#tourbar').is_visible();click('play')
  click('home');page.wait_for_timeout(1300);click('clean');click('restore')
  log['events']='campus/search/close/home/drag/zoom/night/layers/tour/clean OK'
  log['fps']=ev("""async()=>{let t=performance.now();for(let i=0;i<35;i++){await new Promise(requestAnimationFrame)}return (35000/(performance.now()-t)).toFixed(1)}""")
  page.set_viewport_size({'width':390,'height':844});ev('atlas.home("s")');shot('mobile')
  print(log,flush=True)
 finally:
  print('errors:',errors,'external:',external,flush=True)
  log.update(errors=errors,external=external)
  (out/'browser.json').write_text(json.dumps(log,indent=2,ensure_ascii=False),encoding='utf8')
  b.close()
