"""Play a full ride, call an empty car and walk through the real landing doors."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import math,sys
root=Path(__file__).resolve().parents[1]
shots=root/'WalkV2'/'qa'/'campus07'
shots.mkdir(exist_ok=True,parents=True)
def run(p,base):
    errors=[]
    def fail(m):
        errors.append(str(m))
        print('ERR',str(m)[:320],flush=True)
    p.on('pageerror',fail)
    p.on('console',lambda c:fail(c.text) if c.type=='error' else None)
    p.goto(base+'?capture=1&view=first',timeout=90000)
    ev=p.evaluate
    p.wait_for_function("window.sjReady===true",timeout=80000)
    ev("atlas.freeze()")
    k=p.keyboard
    st=lambda:ev('walk.state()')
    lift=lambda:ev('walk.lift()')
    def tick(t=.13):
        ev('walk.tick(%s);atlas.render()'%t)
    def shot(name):
        if '--fast' in sys.argv:return
        ev("atlas.render()");p.wait_for_timeout(110)
        p.screenshot(path=shots/(name+'.jpg'),quality=93)
    def place(i):
        ev('walk.pose(-165.62,%s,-210.67,Math.PI,.015)'%([.18,5.3,9.8,14.3,18.8,23.3,27.8,32.3][i-1]));tick()
    def action(key='e',t=1.1):
        k.press(key);tick(t)
    k.press('5');tick()
    k.press('l');p.locator('#floorList button').nth(1).click();tick(.2)
    shot('hall07');print(st(),lift(),flush=True)
    k.down('w');tick(2);k.up('w');tick(.3)
    assert st()['pos'][2]<-208.72,st()
    place(2);action(t=.43)
    assert 0<lift()['aperture']<1,lift()
    shot('opening07');tick(.69);shot('open07')
    assert lift()['phase']=='open',lift()
    k.down('w');tick(2.7);k.up('w')
    print('enter',st(),lift(),flush=True)
    shot('panel07');assert p.is_visible('#liftPanel')
    action('8',.32);shot('closing07')
    tick(3.44);shot('moving07')
    print('going up',st(),lift(),flush=True)
    assert lift()['phase']=='moving' and 6<st()['pos'][1]<31 and abs(st()['pos'][1]-lift()['Y'])<.01
    tick(8);print('arrival',st(),lift(),flush=True)
    assert lift()['mode']=='' and lift()['at']==7 and abs(st()['pos'][1]-32.3)<.05 and st()['pos'][2]<-209
    assert 6 in ev('walk.activity().scores')
    shot('arrive07');tick(5.6)
    p.set_viewport_size({'width':780,'height':360});place(1)
    p.click('#callCar');tick(4)
    assert lift()['phase']=='moving' and abs(st()['pos'][1]-.18)<.05
    tick(5.6);print('called from 1F',lift(),flush=True)
    assert lift()['phase']=='open' and lift()['at']==0
    p.click('#callCar');tick(2.5)
    assert p.is_visible('#liftPanel')
    shot('mobileLift07');assert ev("document.querySelector('#getOut').getBoundingClientRect().bottom<=innerHeight")
    p.locator('#liftLevels button').nth(3).click();tick(8)
    assert abs(st()['pos'][1]-14.3)<.02
    for i in [6,3,7,5,2]:
        ev('walk.face(Math.PI)');tick(.1)
        if lift()['phase']!='open':
            action(t=1.2)
        action(t=2.8);assert p.is_visible('#liftPanel'),(i,lift(),st())
        action(str(i),13);assert lift()['at']==i-1 and lift()['mode']=='',(i,lift(),st())
    print('PASS 2→8, empty 8→1, 1→4→6→3→7→5→2, closed collision, mobile and stamp',flush=True)
    assert not errors
if __name__=='__main__':
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='chrome',headless=True,args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
        p=b.new_page(viewport={'width':1440,'height':810})
        p.set_default_timeout(6000)
        run(p,next((a for a in sys.argv if a.startswith('http')),(root/'dist'/'石院漫游-双人设试玩.html').as_uri()))
        b.close()
