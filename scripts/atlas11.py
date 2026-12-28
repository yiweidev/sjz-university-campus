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

# Each marker has a distinct meaning: a roof centre, a doorway, a street
# intersection or a neighbourhood. None of these are parcel corner surveys.
SOURCE_GROUPS = (
    ('s_pitch s_sport','球场内场','内场四角据 OSM。周围跑道、看台及附属区域按影像估计。'),
    ('s_mixue10','门店点位','OSM 节点 9650894563。定位点落在店内，朝街门面在南侧。'),
    ('s_cross11','道路交点','由 OSM 道路中心线求交，路口渠化与标线按现场功能推定。'),
    ('s_gate','校名石','三旗与校名石位置据校方东门照片和俯视影像估计。校名石位于大门以内。'),
    ('s_plaza','喷泉中心','圆形旱喷泉位于图书馆以东。水柱高度、颜色和变化节奏为游戏设计。'),
    ('s_southgate s_shop','街景辨识','依据现场照片确定相对位置。出校右侧沿街是好想来，门岗在店铺和通道之间。'),
    ('s_lib','南图馆舍','四段大台阶与钟楼按馆舍照片估计。八楼北侧文库和南侧壁画馆据馆方介绍。'),
    ('s_admin','行政楼','灰白门架与西翼红砖窗带参考实景图。门架朝向和占地按照片与俯视影像推定。'),
    ('s_east','尚德楼','南侧塔楼、北侧弧厅、东向前庭取相对位置。门洞和报告厅内部按通行功能推定。'),
    ('s_learn s_study','教学楼','方位参考考点图和东门轴线实拍。圆孔与菱形孔来自相应立面。'),
    ('s_lab s_west s_activity11 s_hall','教学与场馆','楼群位置据校图，屋顶轮廓参考俯视影像。室内布置与层高待核。'),
    ('s_life','公寓组团','两列三排六栋，入口按相对方位区分。六人间和七人间为示范。'),
    ('s_lifeservice s_dining2 s_service10','生活服务','占地据俯视影像。功能分配、食堂编号、摊位和入口待核。'),
    ('s_parking','生活区停车场','据俯视影像估计，停车列、车辆颜色及林下庭院设施为场景设计。'),
    ('s_north11 s_se11 n_south11 n_gate','校园出入口','方位依据校图，围墙开口与门岗尺寸据道路关系推定。'),
    ('n_side','东侧教学庭院','行知讲堂归属实训中心据校方信息，所在楼翼与座席布置待核。'),
    ('n_chem11','西侧教学庭院','化工制药实验中心与综合楼相对方位参考引导图，门廊与院落按图估计。'),
    ('n_hall n_lib','北区主要馆舍','外轮廓参考俯视影像，窗带、金字、拱门与花木参考实景图。室内待核。'),
    ('n_court n_qiyuan','庭院景观','园林与廊亭按照片近似。许愿池、荷灯和校猫为互动场景。'),
    ('n_wings n_east n_life n_sport','北区楼群与操场','按俯视影像估计楼群、跑道方向和轮廓。楼高、朝向与功能待实测确认。'),
    ('s_think s_arrive10','公共设施','按公开景观和交通资料估计，具体安装位置与尺寸待核。'),
)
SOURCES={key:(kind,note) for keys,kind,note in SOURCE_GROUPS for key in keys.split()}


def ledger(payload,destination):
    """UTF-8 BOM for desktop spreadsheet apps. No imagery embedded in CSV."""
    import csv
    with destination.open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow(['校区','编号','导览名称','参考对象','图幅向东 x (m)','图幅向南 y (m)',
                      '推算经度 WGS84','推算纬度 WGS84','依据及待复核内容'])
        for s in ('s','n'):
            for i,name,x,y,basis,lng,lat in payload[s]['points']:
                out.writerow(['南校区' if s=='s' else '北校区',i,name,SOURCES.get(i,("模拟入口",))[0],x,y,lng,lat,basis])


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
        for group in BUILDINGS+['s_sportwing13','n_sportwing13','n_chem11','n_xingzhi_in','s_activity11','s_sdwing11','n_approach11']:
            if group[0]==k:building[group]=outlines(pts,group,(w,h))
        f=features(k)
        roads=[round_xy(plan(k,i)) for i,a in f.items() if a['properties'].get('highway')]
        fields=[round_xy(plan(k,i)) for i in (1296659408,1296659409)] if k=='s' else []
        poi=[]
        for a in markers:
            if a['site']!=k:continue
            x=a['p'][0]-OFFSETS[k][0]; y=-a['p'][1]-OFFSETS[k][1]
            i=a['id']
            basis=SOURCES[i][1]
            poi.append([i,a['name'],round(x,2),round(y,2),basis,*[round(q,6) for q in geographic(k,x,y)]])
        for v in json.loads((ROOT/'data/levels12.json').read_text('utf8')):
            if v['site']!=k or not v.get('portal'):continue
            u=v['portal'][0];o=v['origin'];axis=v['u']
            x,y=[o[j]+u*axis[j]-OFFSETS[k][j] for j in (0,1)]
            poi.append([k+'_door14_'+v['key'],v['name']+' · 入口',round(x,2),round(y,2),
                        '游戏通行口 · '+v['entry']+'。未经实测，位置与朝向为推定。',
                        *[round(q,6) for q in geographic(k,x,y)]])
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
    assert set(SOURCES)=={m['id'] for m in markers}, 'Review the provenance of new or obsolete markers'
    ledger(payload,out.parent/'石院漫游-1.4-双校区逐点核对表.csv')
    out.write_text(template.replace('/*MODEL*/',json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')),'utf8')
    print(out,sum(len(p['points']) for p in payload.values()),'points',sum(len(x['buildings']) for x in payload.values()),'building groups')

if __name__=='__main__':
    build()
