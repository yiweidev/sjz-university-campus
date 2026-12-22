"""Title choreography, vector folds and final mastering from the lossless animation."""
import subprocess,os,sys
from pathlib import Path
import imageio_ffmpeg
root=Path(__file__).resolve().parents[1];os.chdir(root)
(root/'qa/film').mkdir(parents=True,exist_ok=True)
(root/'assets').mkdir(exist_ok=True)
ff=imageio_ffmpeg.get_ffmpeg_exe()
header="""[Script Info]
Title: 纸飞机的三十秒
ScriptType: v4.00+
PlayResX: 2560
PlayResY: 1440
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Art,Microsoft YaHei,64,&H00FFFFFF,&H00FFFFFF,&H00362614,&H801F1F1F,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
lines=[]
def tm(t):
 h=round(t*100)
 return f'0:{h//6000:02d}:{h//100%60:02d}.{h%100:02d}'
def color(h):return '&H'+h[4:6]+h[2:4]+h[0:2]+'&'
def add(start,end,z,tags,text):
 lines.append(f'Dialogue: {z},{tm(start)},{tm(end)},Art,,0,0,0,,{{'+tags+'}'+text)
def shape(start,end,coords,fill,extra='',layer=1):
 add(start,end,layer,r'\an7\p1\bord0\shad0\c'+color(fill)+extra,coords)
def words(t,e,x,y,text,size,fill,font='Microsoft YaHei',spacing=0,bold=False,lift=14,fade=250,extra=''):
 move=fr'\move({x},{y+lift},{x},{y},0,480)\fad({fade},240)'
 add(t,e,4,fr'\an7\fn{font}\fs{size}\fsp{spacing}\b{int(bold)}\c'+color(fill)+move+extra,text)
def poly(points):
 return 'm '+' l '.join(f'{int(x)} {int(y)}' for x,y in points)
def paper(t,e,x,y,w):
 for j,(clr,pts) in enumerate([('FF5924',[(0,31),(85,0),(31,40)]),('C34122',[(31,40),(33,61),(85,0)]),('F6842C',[(33,47),(85,0),(65,63)]),('FFF1C8',[(33,47),(85,0),(31,40)])]):
  path=poly([(a*w/85,b*w/85) for a,b in pts])
  shape(t,e,path,clr,fr'\pos({x},{y})\fad(180,260)',3)
ink='133D3D';cream='FFF7DF';hot='FF6525'
def title(start,end,final=False):
 x,y=136,102
 paper(start,end,x,y+3,68)
 words(start+.08,end,x+92,y+9,'SHIJIAZHUANG  UNIVERSITY',32,ink,'Arial',4.4,True,8)
 name='纸飞机的三十秒' if not final else '石家庄学院'
 for i,ch in enumerate(name):
  words(start+.17+.044*i,end,x-6+117*i,y+73,ch,116,ink,'KaiTi',0,True,26,230)
 subtitle='石家庄学院   /   南校区' if not final else '纸飞机的三十秒   /   三维校园短片'
 words(start+.56,end,x+4,y+217,subtitle,39,ink,'Microsoft YaHei',4,False,11)
title(1.10,3.83)
title(26.08,30.1,True)
def location(t,e,i,label,en):
 # Creased bookmark at lower left. White line illustration changes with the site.
 x=115;y=1166;w=560
 move=fr'\move({x-44},{y},{x},{y},0,350)\fad(175,290)'
 shape(t,e,poly([(0,0),(w+48,0),(w-8,147),(0,147)]),'0D3235',move+r'\alpha&H26&')
 shape(t,e,poly([(0,0),(9,0),(9,147),(0,147)]),hot,move,2)
 shape(t,e,poly([(w,0),(w+48,0),(w+36,30)]),hot,move,2)
 words(t+.12,e,x+148,y+20,label,56,cream,'Microsoft YaHei',6,True,15)
 words(t+.19,e,x+151,y+91,en,26,'FFCC91','Arial',3.45,True,9)
 def stroke(path,width=2.5,clr=cream):
  add(t+.16,e,3,fr'\an7\pos({x+32},{y+28})\fad(240,260)\p1\bord{width}\1a&HFF&\3c'+color(clr),path)
 if i==1:
  stroke('m 0 18 l 90 9 m 10 18 l 10 73 80 73 80 14 m 21 26 l 21 72 m 68 21 l 68 72 m 30 72 l 30 46 b 30 31 59 31 59 46 l 59 72 m 4 80 l 86 80')
 elif i==2:
  stroke('m 3 31 l 3 70 b 17 66 28 64 46 76 b 61 64 73 66 89 70 l 89 31 m 46 66 l 46 27 b 35 13 20 13 11 16 l 11 61 b 24 58 37 60 46 67 b 55 59 67 58 81 61 l 81 16 b 63 14 56 15 46 27')
 elif i==3:
  stroke('m 2 22 l 91 7 m 9 22 l 9 75 84 75 84 11 m 20 24 l 20 75 m 31 34 l 71 34 71 75 m 31 46 l 71 46 m 31 57 l 71 57 m 42 35 l 42 74 m 58 35 l 58 74')
 else:
  stroke('m 3 45 b 3 6 88 6 88 45 b 88 84 3 84 3 45 m 12 45 b 12 19 79 19 79 45 b 79 71 12 71 12 45 m 27 32 l 64 32 64 58 27 58 27 32 m 46 32 l 46 58')
for data in [(4.5,8.65,1,'尚知楼','01   /   THE PLAZA'),(9.5,13.6,2,'图书馆','02   /   LIBRARY'),(14.48,18.64,3,'尚学楼','03   /   ROOFTOPS'),(19.58,23.68,4,'田径场','04   /   THE TRACK')]:
 location(*data)
# A pair of diagonal, folded paper wipes, each spanning 0.4 seconds.
def wipe(cut,reverse):
 t=cut-6/30;e=cut+6/30
 for j,(clr,coords) in enumerate([('FF6B25',[(0,1440),(750,0),(1880,0),(1140,1440)]),('FFF2D8',[(930,1440),(1670,0),(3450,0),(2710,1440)]),('FFE0A3',[(1380,1440),(3450,0),(2710,1440)]),('FBA051',[(2680,1440),(3420,0),(3490,0),(2750,1440)])]):
  coords=[(int(1745+(x-1745)*1.44),y) for x,y in coords]
  if reverse: coords=[(3490-x,y) for x,y in coords]
  start=-4450 if not reverse else 3500;stop=3500 if not reverse else -4450
  shape(t,e,poly(coords),clr,fr'\move({start},0,{stop},0)',8+j)
wipe(14,False);wipe(24,True)
Path('assets/film.ass').write_text(header+'\n'.join(lines)+'\n',encoding='utf-8-sig')
vf="scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv444p,eq=contrast=1.045:saturation=1.085:brightness=0.003,ass=assets/film.ass,fade=t=in:st=0:d=0.26,fade=t=out:st=29.53:d=0.47,format=yuv420p"
def export():
 final='dist/B-纸飞机的三十秒.mp4'
 subprocess.run([ff,'-loglevel','warning','-y','-framerate','30','-start_number','1','-i','frames/%04d.png','-i','assets/score.wav','-map','0:v','-map','1:a','-vf',vf,'-fps_mode','cfr','-r','30','-c:v','libx264','-preset','fast','-threads','8','-crf','16','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','-metadata','title=纸飞机的三十秒 · 石家庄学院','-t','30','dist/.mastering.mp4'],check=True)
 os.replace('dist/.mastering.mp4',final)
if '--preview' in sys.argv:
 for im,at in [(65,65),(222,222),(392,392),(490,490),(646,646),(900,853),(419,420)]:
  file=f'frames/{im:04}.png'
  if not Path(file).exists():file=f'qa/film/high-{im:04}.png'
  if not Path(file).exists():file=f'qa/film/test-{im:04}.png'
  if im==419 and not Path(file).exists():file='qa/film/high-0392.png'
  fil=f'setpts=PTS+{at}/30/TB,'+vf+',scale=1280:720'
  subprocess.run([ff,'-y','-loglevel','error','-i',file,'-vf',fil,'-frames:v','1','-q:v','2',f'qa/film/edit-{im}.jpg'],check=True)
elif '--titles-only' not in sys.argv:export()
