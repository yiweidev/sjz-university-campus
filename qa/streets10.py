"""Public realm walks, far-side pavements, service POIs and city LOD in Chrome."""
from math import atan2, hypot, pi
from pathlib import Path
import sys
from link09 import launch, enter, advance, pose, errors, sync_playwright

OUT=Path(__file__).resolve().parents[1]/'WalkV2'/'qa'/'campus10'/'streets'
OUT.mkdir(parents=True,exist_ok=True)

def run(p):
    e=p.evaluate
    k=p.keyboard
    state=lambda:e('walk.state()')
    def shot(name,a=0,tilt=0,period='day'):
        e('([a,h,l])=>{atlas.setLight(l);walk.face(a,h);atlas.render()}',[a,tilt,period])
        assert 'city10' in ''.join(e('atlas.state().city'))
        if '--fast' in sys.argv:return
        e("document.querySelector('#walkUI').style.visibility='hidden';atlas.render()")
        p.wait_for_timeout(125)
        p.screenshot(path=OUT/(name+'.jpg'),quality=94)
        e("document.querySelector('#walkUI').style.visibility=''")
    def warp(i,x,z):
        k.press('q')
        p.click(f'#tripList [data-trip="{i}"]')
        e('atlas.freeze()')
        advance(p)
        s=state()
        assert s['site']==('n' if z<-1000 else 's') and hypot(x-s['pos'][0],z-s['pos'][2])<1.4,s
    def go(x,z):
        e('atlas.freeze()')
        px,_,pz=state()['pos']
        e('a=>walk.face(a)',atan2(x-px,pz-z))
        k.down('Shift');k.down('w')
        try:e('dt=>walk.tick(dt)',hypot(x-px,z-pz)/4.55)
        finally:k.up('w');k.up('Shift')
        advance(p,.65)
        s=state()
        assert s['grounded'] and -.001<=s['pos'][1]<.35 and hypot(x-s['pos'][0],z-s['pos'][2])<.5,(x,z,s)
    e("atlas.setLight('day')")
    k.press('r');advance(p)
    shot('east',pi/2,-.079)
    # The centred hedge islands now split the approach into two lanes.
    go(201,-230)
    go(265,-230)
    go(281,-223)
    go(302,-223)
    shot('boulevard',.71,-.088)
    go(335,-223)
    shot('towards-gate',-pi/2,-.061,'sunset')
    go(281,-223)
    go(265,-230)
    go(201,-230)
    go(201,-223)
    print('PASS east gate pedestrian lane to the far side of Zhufeng and back',flush=True)
    warp(15,293,-249)
    shot('bus',1.06,-.073)
    shot('bus-night',1.06,-.073,'night')
    pose(p,302.7,-246,-.91,.19)
    shot('station',-.49,-.08)
    pose(p,299,-266,0,.16)
    shot('fence',-.46,-.05)
    warp(14,206.77,512)
    shot('mixue',-.077,-.16)
    shot('mixue-dusk',-.077,-.16,'sunset')
    warp(17,-65,441)
    shot('service',-1.57,-.063)
    pose(p,-68,428,0,.17)
    shot('market',-1.12,-.21)
    pose(p,-68,454,0,.17)
    shot('parcel',-2.05,-.19)
    k.press('7');advance(p)
    go(10.4,553)
    shot('xueyuan',-1.34,-.067)
    go(10.4,515)
    print('PASS service block, Mixue exterior and Xueyuan crossing',flush=True)
    pose(p,121,275,0,.37)
    shot('ping-pong',-.84,.16)
    pose(p,-54,-325,0,.17)
    shot('west',-1.57,-.12)
    warp(16,406.7,-2050)
    shot('north-out',0,-.07)
    go(406.7,-2103)
    shot('yuhua',2.16,-.052,'dawn')
    go(406.7,-2034)
    shot('north-in',pi,-.07)
    pose(p,584.7,-1710,0,.16)
    shot('north-food',pi,-.18)
    pose(p,349,-1679,0,.16)
    shot('north-home',-.53,-.29)
    print('PASS north gate and Yuhua East Rd both ways',flush=True)
    assert not errors,errors[:3]

def overview(b,url):
    p=b.new_page(viewport={'width':1400,'height':830})
    p.on('pageerror',lambda err:errors.append(str(err)))
    p.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
    try:
        p.goto(url+'?capture=1&map=1',timeout=90000)
        p.wait_for_function('window.sjReady===true',timeout=85000)
        for campus in ('s','n'):
            s=p.evaluate('site=>{atlas.freeze();atlas.home(site);atlas.render();return atlas.state()}',campus)
            assert s['site']==campus and s['eye'][1]>410 and not s['city'],s
            assert s['treeCount']>300 and s['tri']>300000,s
            if '--fast' not in sys.argv:
                p.wait_for_timeout(200)
                p.screenshot(path=OUT/('overview-'+campus+'.jpg'),quality=94)
        assert not errors,errors[:3]
        print('PASS both overviews, hidden city backdrop, tree batches restored',flush=True)
    finally:
        p.close()

if __name__=='__main__':
    with sync_playwright() as pw:
        b=launch(pw)
        url=next((v for v in sys.argv if v.startswith('http')),'http://127.0.0.1:5190/').rstrip('/')+'/'
        p=enter(b,url,online=False)
        run(p)
        p.close()
        overview(b,url)
        b.close()
