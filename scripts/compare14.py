"""Local reference book. Keep personal photos and the output outside Git and the website."""
import base64
from html import escape
from urllib.parse import urlparse
from urllib.request import url2pathname
import json
from math import atan2, degrees, dist
from pathlib import Path

from compare13 import ROOT, GROUPS, QA, dataurl, run, outlines, read_model

DEST = ROOT/'dist'
AFTER = QA.parent/'real14/after'


def read(path):
    return json.loads(path.read_text('utf8'))


def schematic(w, shot):
    """Project the game camera, room label anchors, entrances and circulation into the wing basis."""
    x,y,X,Y,*_ = shot['view']
    ox,oy = (198.7,-2130) if w['site']=='n' else (-400,-600)
    floor = shot['storey']
    info = w['details'][floor-1]
    u0,v0 = w['origin']
    span,depth = w['span'],w['depth']
    def local(a,b):
        return [(a+ox-u0)*i+(b+oy-v0)*j for i,j in (w['u'],w['v'])]
    u,v = local(x,y)
    du,dv = local(X,Y)
    assert -2.5<u<span and 0<v<depth,(shot['id'],u,v)
    angle = degrees(atan2(u-du,v-dv))
    scale = min(805/(span+2.5),290/depth)
    left,base = 480-scale*(span-2.5)*.5,272+scale*depth*.5
    def pt(a,b):
        return (left+a*scale,base-b*scale)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="540" viewBox="0 0 960 540" font-family="Microsoft YaHei,sans-serif">',
             '<rect width="960" height="540" fill="#edeae0"/>',
             '<path d="M38 94H922 M38 461H922" stroke="#abc2bb" stroke-width="2"/>',
             f'<text x="910" y="66" text-anchor="end" font-size="28" fill="#1d5146">{escape(w["name"])}　{floor:02d} F</text>']
    def rect(a,b,wide,high,fill,stroke="none"):
        i,j=pt(a,b+high)
        parts.append(f'<rect x="{i}" y="{j}" width="{wide*scale}" height="{high*scale}" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
    def dot(a,b,r,c):
        i,j=pt(a,b)
        parts.append(f'<circle cx="{i}" cy="{j}" r="{r}" fill="{c}"/>')
    rect(0,0,span,depth,'#fbf9ef','#306356')
    if info['rooms']:
        rect(0,0,span,2.9,'#c0d5cb')
        for door,center,*_ in info['rooms']:
            rect(door-.86,2.78,1.72,.5,'#277867')
            dot(center,depth-1,4,'#789184')
    if len(w['details'])>1:
        rect(-2.35,0,4.7,min(9.3,depth),'#ddd3b9','#897959')
        for j in range(10):
            rect(-2.05,2.3+j*.57,4.08,.11,'#958562')
    for a,b,*_ in info['boards']:
        if 0<a<span and 0<b<depth:
            dot(a,b,4,'#3e786a')
    if 'portal' in w and floor==1:
        rect(w['portal'][0]-1,-.17,2,.36,'#b47026')
    i,j=pt(u,v)
    parts += [f'<g transform="translate({i} {j}) rotate({-angle})">',
              '<path d="M0 0L-40 -61 Q0 -78 40 -61Z" fill="#c04c33" opacity=".33"/>',
              '<path d="M0 -34L-10 -12H10Z" fill="#ab3622"/><circle r="10" fill="#ad3c27" stroke="white" stroke-width="4"/></g>',
              '<text x="45" y="507" font-size="21" fill="#365b52">局部示意　·　室内布置推定</text>',
              '<text x="908" y="507" text-anchor="end" font-size="20" fill="#365b52">深绿　导视与门位　　 棕色　楼梯或入口</text></svg>']
    return 'data:image/svg+xml;base64,'+base64.b64encode(''.join(parts).encode()).decode()


def build():
    ledger=run()
    model=read_model(ROOT/'model/campus.glb')
    views=read(ROOT/'data/views13.json')
    locations={w['key']:w for w in read(ROOT/'data/levels12.json')}
    links=read(ROOT/'data/sources14.json')
    actual=read(AFTER/'cameras.json')
    assert set(actual)=={v['id'] for v in views}
    legacy=DEST/'石院漫游-1.3-实景对照.html'
    old={}
    if legacy.exists():
        payload=legacy.read_text('utf8').split('const {shots,ledger}=',1)[1]
        old={s['key']:s for s in json.JSONDecoder().raw_decode(payload)[0]['shots']}
    prior=QA/'after/cameras.json'
    positions=read(prior) if prior.exists() else {}
    groups={g[0]:g[1:] for g in GROUPS}
    shots=[]
    for v in views:
        key=v['id']
        x,y,X,Y,_,pitch,fov=v['view']
        row=dict(key=key,new=dataurl(AFTER/(key+'.jpg')),plan=[x,y],
                 bearing=round(degrees(atan2(X-x,y-Y))%360,1),tilt=round(-degrees(pitch),1),fov=fov)
        if key in groups:
            group,title,source,look,note=groups[key]
            s=old.get(key,{})
            if key in positions:
                assert dist(actual[key],positions[key])<.12
            if key in ('hall','n-wing'):
                south=key=='hall'
                size=(800,1200) if south else (620,620)
                ref=ROOT/'logs'/('south.jpg' if south else 'north.jpg')
                if ref.is_file():
                    s['ref']=ref.resolve().as_uri()
                s['crop']=dict(w=size[0],h=size[1],rect='550 565 179 139' if south else '304 225 179 139',
                               paths=outlines(model,'s_sportwing13' if south else 'n_sportwing13',size))
                look+=' 本次增加铺装、收边和入口衔接。'
                note+=' 铺装抬高了约 8 厘米，取景脚点随地面升高。'
            prior_frame=QA/'after'/(key+'.jpg')
            if str(s.get('ref')).startswith('file:'):
                file=Path(url2pathname(urlparse(s['ref']).path))
                if not file.is_file():
                    s['ref']=None
            row.update(group=group,title=title,source=source,look=look,note=note,
                       old=s.get('new') or (dataurl(prior_frame) if prior_frame.is_file() else None),
                       ref=s.get('ref'),url=s.get('url'),crop=s.get('crop'))
        else:
            row.update(group='北区室内' if v['site']=='n' else '南区室内',sketch=True,
                       ref=schematic(locations[v['wing']],v),source='模型平面 · 推定',
                       title=v['title'],look=v['look'],note=v['source']+'。'+v['note'],
                       url=links.get(v.get('ref') or key))
        shots.append(row)
    page=(ROOT/'scripts/compare13.html').read_text('utf8')
    top,body=page.split('<body>',1)
    body=body.replace('1.3','1.4').replace('1.2','1.3')
    body=body.replace('游戏两版共用取景坐标和视野。','旧机位可拖动对比。新增室内只显示模型方位图与实机，来源链接供查证。')
    dest=DEST/'石院漫游-1.4-实景对照.html'
    data=json.dumps(dict(shots=shots,ledger=ledger),ensure_ascii=False,separators=(',',':'))
    dest.write_text(top+'<body>'+body.replace('/*DATA*/',data.replace('</','<\\/')),'utf8')
    print(dest,len(shots),'views,',sum(bool(s.get('old')) for s in shots),'paired frames')


if __name__=='__main__':
    build()
