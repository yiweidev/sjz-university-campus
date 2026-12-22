from playwright.sync_api import sync_playwright
from pathlib import Path
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True,args=['--enable-gpu','--ignore-gpu-blocklist','--use-angle=d3d11','--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':1080,'height':960},device_scale_factor=1)
 page.on('pageerror',lambda ex:print('ERROR',ex))
 page.goto(next((root/'dist').glob('*试衣间.html')).as_uri())
 page.wait_for_function('window.ready===true',timeout=10000)
 page.evaluate("document.body.classList.add('qa')")
 for f,idx,a,m in [('pair',-1,0,0),('back',-1,3.14,0),('side',0,1.5,0),('female',0,.07,0),('male',1,.04,0),('ride',-1,.41,2),('ride-side',-1,1.26,2),('ride-back',-1,2.92,2),('walk',-1,.59,1)]:
  page.evaluate('(v)=>setView(...v)',[idx,a,m])
  page.wait_for_timeout(260)
  page.screenshot(path=root/'qa'/(f+'.jpg'),quality=94)
 b.close()
