"""Build a local, offline comparison sheet. No aerial imagery enters the web game.

The diagram is obtained from the exported GLB, not the desired building boxes.
External reference layers are opt-in local files. No data is sent anywhere.
"""
import base64
import json
from pathlib import Path
import sys
import cv2
import numpy as np
from survey11 import ROOT, OFFSETS, BORDERS, features, plan, perimeter, geographic
sys.path.insert(0,str(ROOT/'qa'))
from geo11 import read_model,BUILDINGS

def outlines(pts,group,shape):
    # Project the model triangles above a 4 m cutting plane. Retain atria.
    mask=np.zeros((shape[1]*2,shape[0]*2),dtype=np.uint8)
    tri=pts(group,triangles=True).reshape(-1,3,3)
    xy=np.rint(tri[(tri[:,:,2]>4).all(1),:,:2]*2).astype(np.int32)
    v,w=(xy[:,1]-xy[:,0]).T,(xy[:,2]-xy[:,0]).T
    for p in xy[np.abs(v[0]*w[1]-v[1]*w[0])>0]:
        cv2.fillConvexPoly(mask,p,255)
    contours,_=cv2.findContours(mask,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
    return [(cv2.approxPolyDP(c,1.15,True)[:,0,:]/2).tolist() for c in contours if cv2.contourArea(c)>24]

def round_xy(pts):
    return [[round(i,2) for i in p] for p in pts]

def build():
    pts=read_model(ROOT/'model'/'campus.glb')
    markers=json.loads((ROOT/'data/points.json').read_text('utf8'))
    payload={}
    for k,name,w,h in [('s','south',800,1200),('n','north',620,620)]:
        building={}
        for group in BUILDINGS+['n_chem11','n_xingzhi_in','s_activity11']:
            if group[0]==k:building[group]=outlines(pts,group,(w,h))
        f=features(k)
        roads=[round_xy(plan(k,i)) for i,a in f.items() if a['properties'].get('highway')]
        fields=[round_xy(plan(k,i)) for i in (1296659408,1296659409)] if k=='s' else []
        poi=[]
        for a in markers:
            if a['site']!=k:continue
            x=a['p'][0]-OFFSETS[k][0]; y=-a['p'][1]-OFFSETS[k][1]
            i=a['id']
            basis='建筑与导览位置推定'
            if i in ['s_pitch','s_sport']:basis='内场四角按 OSM 校准'
            elif i=='s_mixue10':basis='OSM 店铺点位，非门口'
            elif i=='s_cross11':basis='OSM 道路交点'
            elif i in ('s_east','s_admin','s_west','s_activity11'):basis='方位据考点图，外形与楼高待核'
            elif i.endswith('11') or i in ('s_gate','s_southgate','n_gate'):basis='方位参考校图，落点估计'
            elif i=='n_side':basis='讲堂归属已核，楼翼待核'
            poi.append([i,a['name'],round(x,2),round(y,2),basis,*[round(q,6) for q in geographic(k,x,y)]])
        img=ROOT/'logs'/(name+'.jpg')
        photo=None
        if img.exists():
            assert cv2.imdecode(np.frombuffer(img.read_bytes(),np.uint8),cv2.IMREAD_GRAYSCALE).shape==(h,w)
            photo='data:image/jpeg;base64,'+base64.b64encode(img.read_bytes()).decode('ascii')
        payload[k]=dict(w=w,h=h,campus=round_xy(plan(k,BORDERS[k])),walls=[round_xy(c) for c in perimeter(k)],
                         buildings=building,roads=roads,pitches=fields,points=poi,photo=photo)
    template=(ROOT/'scripts'/'atlas11.html').read_text('utf8')
    out=ROOT/'dist'/'石院漫游-双校区实景校准图.html'
    out.parent.mkdir(exist_ok=True)
    out.write_text(template.replace('/*MODEL*/',json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')),'utf8')
    print(out,len(markers),'points',sum(len(x['buildings']) for x in payload.values()),'building groups')

if __name__=='__main__':
    build()
