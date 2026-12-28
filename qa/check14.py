"""Check the published geometry, actual approach paving and optionally the public static files."""
from hashlib import sha256
import json
import re
import sys
from urllib.request import Request, urlopen
import numpy as np
from geo11 import ROOT, TARGETS, OFFSETS, read_model


def cross(a, b):
    return a[:,0]*b[:,1]-a[:,1]*b[:,0]


def under(triangles, point):
    """Return hits on the real horizontal faces, excluding vertical fascia and higher floors."""
    tri=triangles.reshape(-1,3,3)
    tri=tri[(tri[:,:,2].max(axis=1)<.68)&(tri[:,:,2].min(axis=1)>.024)]
    a,b,c=tri[:,:,:2].transpose(1,0,2)
    e,f=b-a,c-a
    det=cross(e,f)
    i=abs(det)>1e-6
    q=point-a[i]
    u,v=cross(q,f[i])/det[i],cross(e[i],q)/det[i]
    return ((u>=-1e-5)&(v>=-1e-5)&(u+v<=1.00001)).any()


def geometry():
    wings=json.loads((ROOT/'data/levels12.json').read_text('utf8'))
    views=json.loads((ROOT/'data/views13.json').read_text('utf8'))
    extra={w['key']:w for w in wings if w.get('portal')}
    floors=[f['pid'] for w in wings for f in w['details']]
    assert len(wings)==25 and len(extra)==15 and len(set(floors))==86
    assert sum(len(w['details']) for w in extra.values())==39
    assert len({v['id'] for v in views})==29
    yard={site:[f'{site}_yard14_{what}{i}' for what,n in [('gate',g),('bikes',p),('bed',3)] for i in range(n)]
          for site,g,p in [('s',3,4),('n',2,3)]}
    TARGETS.update(floors+yard['n']+yard['s']+['s_apron14','n_apron14','s_admin','s_service10','s_apron10','s_roads10'])
    model=read_model(ROOT/'model/campus.glb')
    for site in yard:
        for uid in yard[site]:
            assert len(model(uid))>=24, uid
        for mat in ('apron14','bond14','asphalt14','drain14','curb14','joint14'):
            assert len(model(site+'_apron14',{'SJ_'+mat}))>=4
    for w in extra.values():
        key,s=w['key'],w['site']
        basis=np.array([w['u'],w['v']])
        assert np.allclose(basis@basis.T,np.eye(2),atol=.0002)
        door=w['portal'][0]
        assert .8<door<w['span']-.8
        xy=np.array(w['origin'])-OFFSETS[s]+door*basis[0]
        for i,detail in enumerate(w['details']):
            p=model(detail['pid'])
            h=w['levels'][i]
            assert detail['boards'] and len(p)>900 and p[:,2].min()<=h+.01 and p[:,2].max()>h+2.3,(key,i)
        # Doorway on the existing street frontage and the older administrative steps
        # are intentionally separate from the freestanding apron meshes.
        groups=[s+'_apron14']
        if key=='admin':groups+=['s_admin']
        if key=='tea':groups+=['s_mixue10','s_apron10','s_roads10','s_up12_tea_F1']
        paved=any(under(model(group,triangles=True),xy-basis[1]*offset)
                  for group in groups for offset in (2.55,1.5,.45))
        assert paved,(key,xy)
    assert len(model('s_up12_sz_F3',{'SJ_skyVault14'}))>80
    print('PASS 15 approaches, 39 new floors, 5 gates, 7 parking strips, planting, drains, dome, 29 cameras')


def published():
    url='https://qihangvip.cn/'
    def get(path,**headers):
        with urlopen(Request(url+path,headers={'Cache-Control':'no-cache',**headers}),timeout=60) as response:
            return response.status,response.headers,response.read()
    html=(ROOT/'index.html').read_bytes()
    assets=set(re.findall(rb'(?:mapdata|rig-boy|rig-girl)-[a-f0-9]{12}\.bin',html))
    assert len(assets)==3
    assert get('')[2]==html,'public index differs'
    for raw in sorted(assets):
        path='assets-v5/'+raw.decode()
        data=(ROOT/path).read_bytes()
        code,headers,chunk=get(path,Range='bytes=256-767')
        assert code==206 and headers['Content-Range']==f'bytes 256-767/{len(data)}' and chunk==data[256:768]
        assert sha256(get(path)[2]).digest()==sha256(data).digest()
        print('PASS HTTP 206 and hash',path)
    health=json.loads(get('healthz')[2])
    assert health['ok'] and health['protocol']==2
    print('PASS published index, binary resources and relay')


if __name__=='__main__':
    geometry()
    if '--online' in sys.argv:
        published()
