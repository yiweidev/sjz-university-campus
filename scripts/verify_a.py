"""Collect repeatable evidence for exported GLB, offline view stability and scene footprint."""
import sys,struct,json,hashlib
from pathlib import Path
import cv2,numpy as np
root=Path(__file__).resolve().parents[1]
qa=root/'qa'
def read(name):return json.loads((qa/name).read_text(encoding='utf8'))
def pixels(name):
 return cv2.imdecode(np.fromfile(qa/(name+'.png'),np.uint8),cv2.IMREAD_COLOR)
with open(root/'model/campus.glb','rb') as fh:
 magic,ver,size,jslen,tag=struct.unpack('<4s4I',fh.read(20))
 assert magic==b'glTF' and ver==2 and size==(root/'model/campus.glb').stat().st_size
 doc=json.loads(fh.read(jslen))
assert not any('uri' in b for b in doc['buffers'])
ids=set(n.get('extras',{}).get('pid') for n in doc['nodes'])
pois=json.loads((root/'data/points.json').read_text(encoding='utf8'))
assert all(p['id'] in ids for p in pois)
stat=read('model.json');browser=read('browser.json')
assert len(pois)==stat['points'] and not browser['errors'] and not browser['external']
report={'scene':stat,'landmarks_verified':len(pois),'offline_browser':browser,'motion':{}}
for j in range(2):
 im=[pixels(f'shift{j}{k}')[112:-110,75:-95].astype(np.float32) for k in range(3)]
 diff=[np.abs(a-b).max(2) for a,b in zip(im,im[1:])]
 changes=np.maximum.reduce(diff)>45
 alternating=(np.minimum.reduce(diff)>45)&(np.abs(im[0]-im[2]).max(2)<12)
 report['motion'][('day','night')[j]]=dict(max_pair_change_percent=round(100*max(np.mean(d>45) for d in diff),4),reversal_percent=round(100*np.mean(alternating),4))
night=[pixels('night'+str(i)) for i in [5,17,29,41]]
report['night_mad']=[round(float(cv2.absdiff(a,b).mean()),3) for a,b in zip(night,night[1:])]
assert all(v>.1 for v in report['night_mad'])
report['sha256']={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (root/'dist').glob('A-*')}
(qa/'a-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(report)
