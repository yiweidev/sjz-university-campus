"""Walk the 0.9 inventory, ceramics and cross-floor course chain in Chrome."""
from pathlib import Path
from math import atan2, hypot, pi
import sys

OUT=Path(__file__).resolve().parents[1]/'WalkV2'/'qa'/'study09'
OUT.mkdir(exist_ok=True,parents=True)

def test(p):
    """Use an already loaded capture page with a fresh local profile."""
    ev=p.evaluate
    k=p.keyboard
    ev('atlas.freeze();atlas.setLight("day")')
    state=lambda:ev('walk.activity()')
    pos=lambda:ev('walk.state().pos')
    def tick(t=.15):
        ev(f'walk.tick({t});atlas.render()')
    def action(key='e',t=.18):
        k.press(key);tick(t)
    def shot(name):
        if '--fast' in sys.argv:return
        p.wait_for_timeout(130)
        p.screenshot(path=OUT/(name+'.jpg'),quality=93)
    def trip(i):
        k.press('q');p.click(f'#tripList [data-trip="{i}"]')
        ev('atlas.freeze()');tick()
    def pose(x,z,y=.18,yaw=0,pitch=.06):
        ev(f'walk.pose({x},{y},{z},{yaw},{pitch})');tick()
    def go(x,z,tolerance=.52):
        px,_,pz=pos()
        ev(f'walk.face({atan2(x-px,pz-z)})')
        d=hypot(x-px,z-pz)
        k.down('Shift');k.down('w')
        ev(f'walk.tick({d/(4.55*(1.23 if state()["buff"]>0 else 1))})')
        k.up('w');k.up('Shift');tick(.68)
        assert hypot(x-pos()[0],z-pos()[2])<tolerance,('missed',x,z,pos(),state()['action'])
    def talk():
        trip(2)
        assert hypot(pos()[0]+80.8,pos()[2]+119.5)<1,('Shangde entrance',pos())
        go(-104.54,-119.5);go(-104.54,-132.5);go(-106.75,-138.65)
        assert state()['action']=='speak',state()
        action()
        assert state()['screen'] and state()['show']>=0 and state()['loan'] is None
        ev('walk.face(-.89,-.29);atlas.render()');shot('lecture')
    trip(0);go(112,-317.24);go(116.8,-317.24)
    assert state()['action']=='loan',state()
    action()
    assert state()['loan']['index']==0 and state()['access']==-1
    shot('loan')
    trip(6)
    k.press('l');p.locator('#floorList button').nth(2).click();tick(.2)
    go(-157.5,-210.45);go(-157.5,-200.63);go(-159.7,-200.63)
    action()
    assert not state()['loan']['collected'],'Floor shortcuts must not bypass the journey'
    k.press('l');p.locator('#floorList button').nth(1).click();tick(.2)
    for key,t in [('e',1.17),('e',2.6),('3',8)]:action(key,t)
    assert state()['access']==2 and 6 in state()['scores'],state()
    go(-157.5,-210.45);go(-157.5,-200.63);go(-159.7,-200.63)
    assert state()['action']=='borrow',state()
    shot('book')
    action();assert state()['loan']['collected']
    talk()
    assert state()['paper']==1 and 0 in state()['scores']
    print('PASS 3F lift, shelf, shortcut rejection, Shangde projection and gold paper',flush=True)
    trip(3);go(121,-417)
    action()
    assert p.locator('#kiln09 canvas').is_visible()
    for i,value in enumerate((93,192,141)):
        p.locator(f'[data-curve="{i}"]').evaluate("(el,n)=>{el.value=n;el.dispatchEvent(new Event('input'))}",value)
    p.click('[data-glaze="2"]');shot('pottery')
    p.click('#fire09');tick(.36)
    assert state()['master']['params']==[93,192,141,2],state()
    assert state()['exhibits']['models']==[1,1] and 3 in state()['scores']
    pose(127.45,-407.92,.18,0,.067);shot('pot')
    pose(-181.7,-215.06,.18,pi,.079);shot('exhibit')
    print('PASS live 3D pottery and both signed exhibits',flush=True)
    trip(5)
    for i,z in enumerate([494.6,492.2,490.55]):
        go(-11.3,z)
        assert state()['spot']==i,state()
        action()
    go(-11.3,498.27);go(-6.4,498.27)
    assert state()['action']=='pay'
    action();assert state()['food']==[1,1,1]
    go(-11.3,498.27);go(-11.3,503.2)
    assert state()['action']=='feed',state()
    action()
    assert state()['kitty'] and state()['food']==[1,0,1]
    go(-11.3,506.6)
    assert state()['cat']['pos'][2]>504
    ev('walk.face(-3.04,.62);atlas.render()');shot('cat')
    p.click('[data-slot="2"]');p.click('#use09');tick(.22)
    assert 89<state()['buff']<90 and state()['food']==[1,0,0]
    ev('walk.face(0)');k.down('w');tick(.73);k.up('w')
    assert ev('walk.state().speed')>1.93
    p.set_viewport_size({'width':780,'height':360});tick();shot('pocket')
    assert p.locator('#pocket09 button').count()==4
    trip(7);shot('pond')
    assert ev("walk.state().site==='n'")
    p.set_viewport_size({'width':1440,'height':810})
    print('PASS checkout, food transfer, cat stamp and following, walk speed and north pond',flush=True)

if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='chrome',headless=True,args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
        p=b.new_page(viewport={'width':1440,'height':810})
        errors=[]
        def error(e):
            errors.append(str(e)[:510]);print('ERR',errors[-1],flush=True)
        p.on('pageerror',error)
        p.on('console',lambda m:error(m.text) if m.type=='error' else None)
        p.set_default_timeout(7500)
        path=next((a for a in sys.argv if a.startswith('http')), (OUT.parents[2]/'dist'/'石院漫游-双人设试玩.html').as_uri())
        p.goto(path+'?capture=1&view=first',timeout=90000)
        p.wait_for_function('window.sjReady===true',timeout=90000)
        test(p)
        assert not errors,errors
        b.close()
