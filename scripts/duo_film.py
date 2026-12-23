"""Reproduce the 13-second campus vignette from the locally built WebGL scene."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import base64, os, subprocess, sys, imageio_ffmpeg, json
base=Path(__file__).resolve().parents[1]
os.chdir(base)
preview='--sample' in sys.argv
out=base/'dist/石院漫游-双人同行.mp4'
run=base/'qa/duo'
run.mkdir(exist_ok=True)
ff=imageio_ffmpeg.get_ffmpeg_exe()
size=(1280,720) if preview else (1920,1080)
fps=24
n=13*fps
shots={12,49,95,143,174,222,266,293}
sources=json.loads((base/'data/selected.json').read_text(encoding='utf8'))
credits=' | '.join(m['title']+' by '+m['author']+' '+m['url'] for m in sources)+' | CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ | Modified for campus play: rig, mesh fitting, cloth, animation and lighting. Map data © OpenStreetMap contributors https://www.openstreetmap.org/copyright'
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True,args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--disable-background-timer-throttling'])
 pg=b.new_page(viewport=dict(zip(('width','height'),size)))
 pg.context.set_offline(True)
 errors=[]
 pg.on('pageerror',lambda err:(errors.append(str(err)),print(err,flush=True)))
 pg.goto((base/'dist'/'石院漫游-双人设试玩.html').as_uri()+'?capture=1&map=1&duo=1')
 pg.wait_for_function('window.sjReady && window.duoFrame!==undefined',timeout=30000)
 if not preview:
  enc=subprocess.Popen([ff,'-loglevel','error','-y','-f','image2pipe','-framerate',str(fps),'-c:v','mjpeg','-i','pipe:0','-i',str(next(p/'assets/score.wav' for p in (base,base.parent) if (p/'assets/score.wav').is_file())),'-t','13','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','fast','-threads','4','-crf','16','-af','afade=t=in:d=0.23,afade=t=out:st=11.7:d=1.3','-c:a','aac','-b:a','192k','-metadata','title=石院漫游 · 双人同行','-metadata','comment='+credits,'-movflags','+faststart',str(run/'movie.mp4')],stdin=subprocess.PIPE)
 try:
  for i in (sorted(shots) if preview else range(n)):
   jpg=base64.b64decode(pg.evaluate('n=>window.duoFrame(n)',i))
   if i in shots:(run/('sample' if preview else 'still')/str(i)).parent.mkdir(exist_ok=True)
   if i in shots:(run/('sample' if preview else 'still')/(str(i)+'.jpg')).write_bytes(jpg)
   if not preview:enc.stdin.write(jpg)
   if i%48==0:print(i,'/',n,flush=True)
 finally:
  b.close()
  if not preview:
   enc.stdin.close()
   assert enc.wait()==0
 if errors:raise RuntimeError(errors)
 if not preview:
  (run/'movie.mp4').replace(out)
  print(out,out.stat().st_size)
