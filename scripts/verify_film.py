"""Decode and measure the exported movie. A small frame sheet is for visual inspection."""
from pathlib import Path
import subprocess, hashlib, re, json, os
import numpy as np
from PIL import Image, ImageDraw
import imageio_ffmpeg

os.chdir(Path(__file__).resolve().parents[1])
out = Path('qa/film')
out.mkdir(parents=True, exist_ok=True)
movie = Path('dist/B-纸飞机的三十秒.mp4')
ff = imageio_ffmpeg.get_ffmpeg_exe()
base = [ff, '-hide_banner', '-nostats', '-xerror', '-i', str(movie)]
log = out / 'decode.log'
picks = [30,65,116,127,185,252,282,355,395,421,470,543,582,658,701,739,800,858]
W,H = 416,234
sheet = Image.new('RGB', (W*3, (H+22)*6), '#0b242a')
draw = ImageDraw.Draw(sheet)
diffs, black, previous = [], [], None
n = 0
with log.open('wb') as trace:
    p = subprocess.Popen(base + ['-vf',f'scale={W}:{H},showinfo','-an','-fps_mode','passthrough',
                         '-pix_fmt','rgb24','-f','rawvideo','pipe:1'], stdout=subprocess.PIPE, stderr=trace)
    while True:
        buf = p.stdout.read(W*H*3)
        if not buf:
            break
        n += 1
        frame = np.frombuffer(buf, dtype=np.uint8).astype(np.int16)
        if frame.mean() < 5:
            black.append(n)
        if previous is not None:
            diffs.append(float(np.abs(frame-previous).mean()))
        previous = frame
        if n in picks:
            i = picks.index(n)
            x, y = i%3*W, i//3*(H+22)
            sheet.paste(Image.frombytes('RGB',(W,H),buf),(x,y))
            draw.text((x+9,y+H+4),f'{n:04d}    {(n-1)/30:05.2f} s',fill='#ffdeb0')
    assert p.wait()==0, 'Decode failed'
sheet.save(out/'contact.jpg',quality=91)
info = log.read_text(encoding='utf8',errors='replace')
assert '2560x1440' in info and '30 fps' in info and 'Video: h264' in info
assert 'Audio: aac' in info and '48000 Hz, stereo' in info
assert 'Duration: 00:00:30.00' in info
pts = [float(x) for x in re.findall(r'\bpts_time: *([\d.]+)',info)]
assert len(pts)==n==900 and max(abs(t-i/30) for i,t in enumerate(pts))<.0001
assert not any(10<i<885 for i in black)
assert min(diffs)>0
stats = subprocess.run(base+['-vn','-af','ebur128=peak=true','-f','null','-'],
                       stderr=subprocess.PIPE,check=True).stderr.decode('utf8','replace').split('Summary:')[-1]
lufs = float(re.search(r'\bI:\s*([-\d.]+) LUFS',stats).group(1))
peak = float(re.search(r'Peak:\s*([-\d.]+) dBFS',stats).group(1))
assert -20<lufs<-12 and peak<0
subprocess.run([ff,'-v','error','-y','-ss','2.133','-i',str(movie),'-frames:v','1','-q:v','2',
                '-vf','scale=1600:900',str(out/'cover.jpg')],check=True)
report = dict(file=movie.name, sha256=hashlib.sha256(movie.read_bytes()).hexdigest(), bytes=movie.stat().st_size,
              video='H.264 2560x1440', frames=n, fps=30, duration=30.0, timestamps_ok=True,
              dark_frames=black, consecutive_identical_frames_at_416px=diffs.count(0),
              largest_changes=[int(i)+2 for i in np.argsort(diffs)[-12:][::-1]],
              audio='AAC 48000 Hz stereo', integrated_lufs=lufs, true_peak_dbtp=peak)
out.joinpath('master.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n', encoding='utf8')
print(report)
