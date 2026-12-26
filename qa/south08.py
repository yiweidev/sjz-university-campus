"""Check the south exit, the west-side shop and the parking lot in the built game."""
import math
import sys
from daylight08 import base, out, sync_playwright


def test(page, url):
    ev, keys = page.evaluate, page.keyboard
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda m: errors.append(m.text[:600]) if m.type == 'error' else None)
    page.goto(url + '?capture=1&view=first', timeout=90000)
    page.wait_for_function('window.sjReady===true', timeout=90000)
    ev("""atlas.freeze();atlas.setLight('day');
        document.querySelector('#walkUI').style.visibility='hidden';
        document.querySelectorAll('.credit').forEach(el=>el.style.visibility='hidden')""")
    def pose(x,z,yaw=0,pitch=-.09):
        ev(f'walk.pose({x},.16,{z},{yaw},{pitch});walk.tick(.14);atlas.render()')
    def shot(name):
        if '--fast' in sys.argv:return
        page.wait_for_timeout(105)
        page.screenshot(path=out/(name+'.jpg'),quality=95)
    def pos():
        return ev('walk.state().pos')
    def move(t):
        keys.down('w')
        keys.down('Shift')
        ev(f'walk.tick({t});atlas.render()')
        keys.up('w')
        keys.up('Shift')
        ev('walk.tick(.69);atlas.render()')
    def walk(x,z):
        px,_,pz=pos()
        ev(f'walk.face({math.atan2(x-px,pz-z)})')
        move(math.hypot(x-px,z-pz)/4.55)
        print('target',x,z,'actual',pos(),flush=True)
        assert math.hypot(x-pos()[0],z-pos()[2])<1.1
    assert not errors,errors
    keys.press('7')
    ev('walk.tick(.3);atlas.render()')
    assert abs(pos()[0]-10.4)<.15 and pos()[2]>502 and ev('atlas.gate()')==0
    pose(9.3,505.5,-.032,-.111);shot('gate')
    pose(7.25,512.6,-.142,-.201);shot('street')
    pose(3.9,510.6,-.495,-.158);shot('corner')
    pose(-3.2,510.75,-.612,-.195);shot('shop')
    ev("atlas.setLight('night');atlas.render()");shot('shop-night')
    pose(7.3,510.6,-.118,-.143);shot('gate-night')
    ev("atlas.setLight('day')")
    pose(10.4,480,math.pi,0)
    walk(10.4,491.3)
    assert ev('atlas.gate()')==1
    shot('exit')
    walk(10.4,506.47)
    walk(-11.3,506.47)
    walk(-11.3,494.6)
    assert ev('walk.activity().spot')==0
    shot('inside')
    pose(10.4,516)
    keys.press('b')
    move(2.3)
    print('Cycling through gate',pos(),flush=True)
    assert pos()[2]<483 and ev('walk.state().riding')
    keys.press('b')
    ev("document.querySelector('#walkUI').style.visibility=''")
    keys.press('t')
    page.locator('#warpPins [title="生活区停车场"]').first.click()
    ev('atlas.freeze();walk.tick(.1);atlas.render()')
    assert abs(pos()[0]+32.9)<.2 and abs(pos()[2]-384)<.2
    ev("document.querySelector('#walkUI').style.visibility='hidden'")
    shot('parking')
    pose(-49,351,-1.11,.13);shot('parked')
    pose(-49,381,.043,.08);shot('aisle')
    pose(-32.9,358,-.98,.116);shot('sedan')
    pose(-30,385,-.86,.082);shot('cars')
    pose(-49,382)
    walk(-49,340.4)
    ev('walk.face(-Math.PI/2)')
    move(1.8)
    print('Collision at vehicle',pos(),flush=True)
    assert -53.8<pos()[0]<-49.1
    assert not errors,errors
    print('PASS storefront, south gate sliding leaves, walking, cycling and parked car collision')


if __name__=='__main__':
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='chrome',headless=True,args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
        p=b.new_page(viewport={'width':1440,'height':810})
        test(p,next((a for a in sys.argv if a.startswith('http')),(base/'dist'/'石院漫游-双人设试玩.html').as_uri()))
        b.close()
