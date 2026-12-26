"""Walk through the exterior doors, both room types and all five stair returns."""
import math,sys
from link09 import launch,enter,snap,errors,pose,sync_playwright

def run(p):
    ev=p.evaluate
    k=p.keyboard
    def go(x,z,y=None):
        a,_,b=ev('walk.state().pos')
        angle=math.atan2(x-a,b-z)
        ev(f'walk.face({angle})')
        k.down('w');k.down('Shift')
        ev(f'walk.tick({math.hypot(x-a,z-b)/4.55})')
        k.up('Shift');k.up('w')
        ev('walk.tick(.68)')
        v,h,w=ev('walk.state().pos')
        assert math.hypot(v-x,w-z)<.41,(x,z,v,h,w)
        if y is not None:assert abs(h-y)<.17,(x,z,y,v,h,w)
    k.press('q');p.click('[data-trip="8"]');ev('atlas.freeze()')
    ev("document.querySelector('#walkUI').style.visibility='hidden';document.querySelectorAll('.credit').forEach(e=>e.style.visibility='hidden')")
    ev('walk.face(0,-.44)');snap(p,'res-front')
    go(147,402,.168)
    ev('walk.face(-1.57,0)');snap(p,'res-hall')
    go(142.43,402)
    go(142.43,405.1,.168)
    ev('walk.face(3.25,.148)');snap(p,'res-six')
    go(142.43,402);go(151.57,402)
    go(151.57,400.07)
    ev('walk.face(.067,.127)');snap(p,'res-seven')
    go(151.57,402)
    for f in range(5):
        go(145.855,402)
        go(145.855,396.94,.168+3.23*(f+.5))
        go(148.145,396.94)
        go(148.145,402,.168+3.23*(f+1))
    go(151.57,402);go(151.57,406)
    ev('walk.face(3.33,.21);atlas.setLight("night")');snap(p,'res-night')
    go(151.57,402)
    for f in range(4,-1,-1):
        go(148.145,402)
        go(148.145,396.94,.168+3.23*(f+.5))
        go(145.855,396.94)
        go(145.855,402,.168+3.23*f)
    go(147,402);go(147,414)
    print('PASS six floors up/down, open six and seven bed rooms',flush=True)
    for x in (147,239):
        for z in (356,402,448):
            pose(p,x,z+11)
            go(x,z,.168);go(x+4.57,z);go(x+4.57,z+5,.168)
    assert not errors,errors[:2]
    print('PASS six exterior entrances and room walk paths',flush=True)

if __name__=='__main__':
    with sync_playwright() as pw:
        b=launch(pw)
        p=enter(b,next((s for s in sys.argv if s.startswith('http')),'http://127.0.0.1:5179/'),online=False)
        run(p)
        b.close()
