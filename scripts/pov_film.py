"""Render the 30-second campus walk using the local game's first-person mode.

Run after building the selected avatar site. Requires Playwright with Chrome,
imageio-ffmpeg, and the score rendered by scripts/score.py. NumPy and SciPy
synthesize footsteps, wheel noise and a bicycle bell. The final 1080p film
supersamples the campus at 3840 x 2160.
Pass --sample for a small contact sheet of all twelve shots.
"""
import base64
import json
from pathlib import Path
import subprocess as sp
import sys

import imageio_ffmpeg
import numpy as np
from playwright.sync_api import sync_playwright
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

base = Path(__file__).resolve().parents[1]
preview = '--sample' in sys.argv
stage = base / 'qa' / 'pov' / ('sample' if preview else 'final')
stage.mkdir(parents=True, exist_ok=True)
size = (800,450) if preview else (3840,2160)
out = base / 'dist' / '石院漫游-第一视角.mp4'
out.parent.mkdir(exist_ok=True)
tracks = [p / 'assets' / 'score.wav' for p in (base,base.parent)]
score = next((p for p in tracks if p.is_file()), None)
ff = imageio_ffmpeg.get_ffmpeg_exe()
n = 900
fps = 30
selected = {i*75+j for i in range(12) for j in (12,41,68)}
credits = ' | '.join(m['title']+' by '+m['author']+' '+m['url'] for m in
                    json.loads((base/'data/selected.json').read_text(encoding='utf8')))
credits += (' | CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ | '
            'Campus adaptation of mesh, rig, cloth, lighting and animation. '
            'Map data © OpenStreetMap contributors https://www.openstreetmap.org/copyright')
def soundscape():
    """Synthesize a light stereo foreground against the original 96 bpm cue."""
    if not score:
        raise FileNotFoundError('Please render the bundled score before recording')
    sr,raw = wavfile.read(score)
    if sr != 48000 or raw.shape!=(sr*30,2) or raw.dtype!=np.int16:
        raise ValueError('Expected the original 30 second stereo score')
    track = raw.astype(float)/32768
    rng = np.random.default_rng(12061)
    def place(when,tone,level,pan=0):
        start=round(when*sr)
        end=min(len(track),start+len(tone))
        stereo=np.sqrt([1-pan,1+pan])
        track[start:end]+=tone[:end-start,None]*stereo*level
    def noise(t,low,high):
        source=rng.normal(size=t.size)
        filt=butter(2,[low,high],'bandpass',fs=sr,output='sos')
        tone=sosfilt(filt,source)
        return tone/np.std(tone)
    t=np.arange(int(sr*.21))/sr
    for chapter in (1,3,4,5,8,9,10):
        running=chapter==5
        # Two footfalls per full stride (src/avatar.js) at in-game speed.
        period = (2.74/4.55 if running else 1.486/1.65) / 2
        for j in range(8 if running else 6):
            speed=rng.uniform(.94,1.07)
            body=noise(t,85,245)*np.exp(-42*t*speed)
            grit=noise(t,840,3100)*np.exp(-50*t*speed)
            sole=noise(t,275,790)*np.exp(-45*np.abs(t-.075))
            step=(body+grit*.31+sole*.3)*(1-np.exp(-300*t))
            at=chapter*2.5+.105+j*period
            place(at,step,.052 if running else .038,(-1)**j*.26)
    t=np.arange(round(sr*2.5))/sr
    for chapter in (2,7,11):
        at=chapter*2.5
        wind=noise(t,115,580)+.22*noise(t,1000,2250)
        tread=.9+.1*np.cos(2*np.pi*(1+1.8*t)*t)
        env=np.interp(t,[0,.28,1.6,2.32,2.5],[0,.38,1,.85,0])
        place(at,wind*tread*env,.011)
    t=np.arange(int(1.55*sr))/sr
    for at,level in ((5.09,.083),(5.32,.049),(17.68,.053),(27.63,.039)):
        phase=2*np.pi*t*1174.66
        tone=np.sin(phase)*np.exp(-3.8*t)+.42*np.sin(phase*1.016)*np.exp(-4.5*t)
        tone+=.34*np.sin(phase*2.48)*np.exp(-9*t)+.11*np.sin(phase*4.07)*np.exp(-13*t)
        place(at,tone*(1-np.exp(-1050*t)),level,.41)
    track*=min(1,.89/np.max(np.abs(track)))
    wavfile.write(stage/'mix.wav',sr,np.rint(track*32767).astype(np.int16))
    return stage/'mix.wav'
def encode():
    mix = soundscape()
    return sp.Popen([ff,'-hide_banner','-v','error','-y','-f','image2pipe',
                     '-threads','1','-framerate',str(fps),'-c:v','mjpeg','-i','pipe:0','-i',str(mix),
                     '-t','30','-filter_threads','1','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
                     '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
                     '-c:v','libx264','-preset','fast','-threads','2','-crf','16',
                     '-c:a','aac','-b:a','192k','-metadata','title=石院漫游 · 第一视角',
                     '-metadata','comment='+credits,'-movflags','+faststart',str(stage/'movie.mp4')],stdin=sp.PIPE)
def montage():
    for i,label in enumerate(('start','mid','end')):
        sp.run([ff,'-hide_banner','-v','error','-y','-i',str(stage/'snap%02d.jpg'),
                '-vf',f'select=eq(mod(n\\,3)\\,{i}),scale=480:270,tile=3x4',
                '-frames:v','1','-q:v','2',str(stage/(label+'.jpg'))],check=True)
def main():
    states,errs,motion = {},[],[]
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='chrome',headless=True,args=['--use-angle=d3d11','--enable-gpu',
            '--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--disable-background-timer-throttling'])
        page=browser.new_page(viewport=dict(zip(('width','height'),size)))
        page.context.set_offline(True)
        page.on('pageerror',lambda e:(errs.append(str(e)),print(str(e)[:180],flush=True)))
        page.goto((base/'dist'/'石院漫游-双人设试玩.html').as_uri()+'?capture=1')
        page.wait_for_function('window.sjReady && window.walk && window.atlas',timeout=45000)
        page.evaluate('window.atlas.freeze()')
        page.evaluate("window.pov = ("+(base/'scripts/pov.js').read_text(encoding='utf8')+")(); true")
        enc = None if preview else encode()
        try:
            for i in range(n):
                frame = page.evaluate('a=>window.pov(a)', {'n':i,'render':i in selected or not preview})
                if frame is None: continue
                current=frame['state']
                shot=i//75
                if current['site']!=('s' if shot<6 else 'n'):
                    raise RuntimeError(f'Wrong campus at frame {i}')
                if current['first'] and current['speed']<1:
                    raise RuntimeError(f'Route blocked at frame {i}')
                motion.append([i,current['player'],current['first'],current['riding'],
                               current['speed'],*current['pos']])
                raw = base64.b64decode(frame['frame'])
                if i in selected:
                    (stage/f'snap{len(states):02d}.jpg').write_bytes(raw)
                    states[i] = frame['state']
                if not preview:
                    enc.stdin.write(raw)
                    if i%75==0: print(i,'/',n,flush=True)
        finally:
            browser.close()
            if enc:
                enc.stdin.close()
                if enc.wait(): raise RuntimeError('FFmpeg encode failed')
    if errs: raise RuntimeError(errs)
    (stage/'states.json').write_text(json.dumps(states,indent=2,ensure_ascii=False),encoding='utf-8')
    (stage/'motion.json').write_text(json.dumps(motion),encoding='utf-8')
    for k in range(12):
        print(k, [round(states[k*75+i]['speed'],2) for i in [12,41,68]])
    montage()
    if not preview:
        if len(motion)!=900 or sum(m[2] for m in motion)!=750:
            raise RuntimeError('Incomplete first-person shots')
        sp.run([ff,'-v','error','-xerror','-threads','2','-i',str(stage/'movie.mp4'),'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
        (stage/'movie.mp4').replace(out)
        print(out,out.stat().st_size)
if __name__=='__main__':
    main()
