"""Exercise the shipped game controller against the compressed campus using Chrome."""
from pathlib import Path
import math, sys, json
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
shots=root/'WalkV2'/'qa'/'library06'/'samples'
shots.mkdir(parents=True,exist_ok=True)
heights=json.loads((root/'data'/'library.json').read_text('utf-8'))['floors']
errors=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',headless=True,args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
    p=b.new_page(viewport={'width':1536,'height':864})
    def fail(e):
        errors.append(str(e))
        print('Error',str(e)[:1000],flush=True)
    p.on('console',lambda c:fail(c.text) if c.type=='error' else None)
    p.on('pageerror',fail)
    addr=next((a for a in sys.argv if a.startswith('http')),None)
    if not addr:
        addr=(root/'dist'/'石院漫游-双人设试玩.html').as_uri()
        p.context.set_offline(True)
    p.goto(addr+'?capture=1&view=first')
    ev=p.evaluate
    p.wait_for_function("window.sjReady===true",timeout=80000)
    ev('atlas.freeze()')
    k=p.keyboard
    def st():
        return ev('walk.state()')
    def shot(name,ui=False):
        if '--fast' in sys.argv: return
        if not ui:
            ev("document.getElementById('walkUI').style.visibility='hidden';document.querySelector('.credit').style.visibility='hidden'")
        ev('atlas.render()')
        p.wait_for_timeout(130)
        p.screenshot(path=shots/(name+'.jpg'),quality=95)
        ev("document.getElementById('walkUI').style.visibility='';document.querySelector('.credit').style.visibility=''")
    def pose(x,z,h,a=-90,e=0):
        ev('walk.pose(%f,%f,%f,%f,%f)'%(x-400,h,z-600,math.radians(a),math.radians(e)))
    def go(x,z):
        now=st()['pos']
        dx=x-400-now[0]
        dz=z-600-now[2]
        ev('walk.face(%s)'%math.atan2(dx,-dz))
        k.down('w');k.down('Shift')
        ev('walk.tick(%s)'%(math.hypot(dx,dz)/4.55))
        k.up('w');k.up('Shift')
        ev('walk.tick(.62)')
        s=st()
        X,Y,Z=s['pos']
        assert s['grounded'] and math.hypot(X+400-x,Z+600-z)<.09,(x,z,s)
        return Y
    k.press('5')
    print('spawn',st(),flush=True)
    shot('steps')
    ev('atlas.setNight(true)');shot('night');ev('atlas.setNight(false)')
    assert abs(go(274,383)-5.3)<.04
    shot('door')
    assert abs(go(258,383)-5.3)<.04
    shot('lobby')
    go(237.2,383);go(237.2,376.2);go(227.9,376.2);go(227.9,373.4)
    assert abs(go(237.2,373.4)-.18)<.04
    print('outside -> second floor -> first floor OK',flush=True)
    for i in range(7):
        mid=go(227.9,373.4)
        assert abs(mid-(heights[i]+heights[i+1])*.5)<.04,mid
        go(227.9,376.2)
        end=go(237.2,376.2)
        assert abs(end-heights[i+1])<.04,end
        print('up',i+2,end,flush=True)
        if i<6: go(237.2,373.4)
    for i in reversed(range(7)):
        go(227.9,376.2);go(227.9,373.4)
        end=go(237.2,373.4)
        assert abs(end-heights[i])<.04,end
        if i: go(237.2,376.2)
    print('Return to ground OK',flush=True)
    for i,h in enumerate(heights):
        k.press('l')
        if i==1: shot('guide',True)
        assert ev("document.querySelector('#libMenu').open")
        p.locator('#floorList button').nth(i).click()
        assert abs(st()['pos'][1]-h)<.05
        k.press('b');assert not st()['riding']
        go(242.5,389.3);go(242.5,400);go(242.5,360)
    print('checked eight lift stops and both wings',flush=True)
    for name,coords in {
        'facade':(324,381,.18,-91,-18),'angle':(302,401,.18,-58,-10),
        'service':(258.8,379.3,5.30,-61,3),'hall':(269.3,382.4,5.31,-88,0),
        'atrium':(232,382,5.30,-125,-66),'computer':(226,419.2,5.3,-15,8),'red':(251.4,401.1,5.3,-172,0),'landing':(238.1,375,9.80,-90,0),
        'stair':(236.8,373.65,9.80,-87,-12),'shelves':(241.8,364.17,9.80,-65,6),
        'books':(237.55,358.28,14.30,-67,8),'study':(253.9,352.2,18.8,-136,9),
        'special':(240.7,358.14,32.3,-61,5),'gallery':(243.2,351.8,.18,-57,5),
        'pods':(224.5,383,23.3,-90,4),'archive':(224.3,384.2,32.3,-85,8),
    }.items():
        pose(*coords);shot(name)
    pose(238.85,389.3,9.8,122,1);shot('hud',True)
    p.set_viewport_size({'width':740,'height':348})
    ev('atlas.render()');p.click('#libGuide');shot('mobile',True)
    assert ev("document.querySelector('#libExit').getBoundingClientRect().bottom<=innerHeight")
    p.click('#libExit')
    assert abs(st()['pos'][0]+93)<.2
    k.press('b')
    assert st()['riding']
    k.down('w');ev('walk.tick(2.6)');k.up('w')
    assert not st()['riding'] and st()['pos'][0]<-105
    k.press('v');k.press('5');k.down('w');k.down('Shift')
    ev('walk.tick(7.4)');shot('third')
    ev('walk.tick(3.1)');k.up('w');k.up('Shift')
    assert st()['pos'][0]<-134 and abs(st()['pos'][1]-5.3)<.04
    print('PASS' if not errors else 'ERROR',ev('atlas.state()'),flush=True)
    b.close()
    assert not errors,errors[:1]
