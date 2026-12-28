"""Play the electric scooter, tandem riding, gifts and timed campus route in Chrome."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys, time
out=Path(__file__).resolve().parents[1]/'WalkV2/qa/campus09'
out.mkdir(parents=True,exist_ok=True)
errors=[]

def enter(browser,url,student='girl',online=True):
    p=browser.new_page(viewport={'width':1400,'height':800},accept_downloads=True)
    p.set_default_timeout(11000)
    def log(msg):
        errors.append(str(msg)[:800])
        if len(errors)<3:print('ERROR',errors[-1],flush=True)
    p.on('pageerror',log)
    p.on('console',lambda m:log(m.text) if m.type=='error' else None)
    p.goto(url+'?capture=1&view=first&student='+student+('&online=1' if online else ''),timeout=90000)
    p.wait_for_function("window.sjReady===true||document.querySelector('#load .error')",timeout=85000)
    p.evaluate('atlas.freeze()')
    if online:p.wait_for_function('walk.room().me>0',timeout=20000)
    return p

def snap(p,name):
    if '--fast' in sys.argv:return
    p.evaluate('atlas.render()')
    p.wait_for_timeout(150)
    p.screenshot(path=out/(name+'.jpg'),quality=94)

def advance(p,seconds=.18):
    p.evaluate(f'walk.tick({seconds});atlas.render()')

def pose(p,x,z,a=0,y=.14,tilt=0):
    p.evaluate(f'walk.pose({x},{y},{z},{a},{tilt});walk.tick(.18);atlas.render()')

def check(p,expr):
    assert p.evaluate(expr),expr

def two(a,b):
    a.click('#meet');a.click('#makeRoom')
    a.wait_for_selector('#myCode:visible')
    code=a.inner_text('#myCode')
    a.click('#exitLobby')
    b.click('#meet');b.fill('#roomCode',code);b.locator('#joinRoom button').click()
    b.wait_for_selector('#myCode:visible')
    b.click('#exitLobby')
    a.wait_for_function("walk.room().people===2")
    advance(a);advance(b)

def test(p,b):
    k=p.keyboard
    pose(p,-5.1,506.1,0,.14,.15)
    check(p,'walk.play().at===1')
    p.evaluate("atlas.setLight('night')")
    snap(p,'shop-dock')
    k.press('u');p.click('#unlock09')
    p.wait_for_function('walk.state().electric')
    advance(p);check(p,'walk.play().lamp>0')
    k.press('v');pose(p,-5.1,506.1,2.702,.14,.18)
    snap(p,'night-vehicle')
    k.press('z')
    p.evaluate("atlas.setLight('day')")
    advance(p);check(p,'walk.play().lamp===0')
    p.evaluate("atlas.setLight('sunset')")
    advance(p);check(p,'walk.play().lamp>0')
    pose(b,-6.24,506.2)
    b.wait_for_function('walk.room().peers.some(p=>p[2]===2)')
    advance(b)
    b.keyboard.press('f')
    b.wait_for_function('walk.room().driver>0')
    p.wait_for_function('walk.room().passenger>0')
    advance(p);advance(b)
    k.down('w');k.down('Shift')
    for _ in range(9):
        advance(p,.09);p.wait_for_timeout(74);advance(b,.09)
    k.up('w');k.up('Shift')
    print('accelerated',p.evaluate('[walk.state(),walk.play()]'),flush=True)
    check(p,'walk.state().speed>18 && walk.play().battery<100')
    check(b,'walk.room().driver>0')
    snap(p,'tandem')
    start_yaw=b.evaluate('walk.state().yaw')
    b.mouse.move(632,320);b.mouse.down();b.mouse.move(927,321,steps=4);b.mouse.up()
    advance(b)
    check(b,f'Math.abs(walk.state().yaw-({start_yaw}))>0.35')
    with b.expect_download() as download:b.keyboard.press('x')
    assert download.value.suggested_filename.endswith('.png')
    b.keyboard.down('p');advance(b,.52);b.keyboard.up('p');advance(b,.12)
    check(b,'walk.plane().flying&&walk.room().driver>0')
    b.keyboard.press('f')
    b.wait_for_function('!walk.room().driver')
    pose(p,-32.92,385.13,.62,.14,.02)
    check(p,'walk.play().at===2&&walk.play().battery===100')
    k.press('b');advance(p)
    p.evaluate("atlas.setLight('day')")
    k.press('v');pose(p,-32.92,389.44,.66,.14,-.07)
    snap(p,'garage')
    p.click('#play09');snap(p,'manual')
    p.click('#pMute');check(p,'walk.play().muted');p.click('#pMute')
    p.click('#playBack')
    print('PASS charging, headlamp, horn, electric tandem, passenger camera and launch',flush=True)

def social(p,b):
    k=p.keyboard
    pose(p,121,-417);k.press('e')
    p.click('[data-glaze="1"]');p.click('#fire09');advance(p)
    b.wait_for_function('walk.activity().exhibits.count>0')
    check(b,'walk.activity().exhibits.models.every(x=>x>0)')
    pose(p,-11.3,490.55);k.press('e');advance(p)
    pose(p,-6.4,498.27);k.press('e');advance(p)
    check(p,'walk.activity().food[2]===1')
    pose(b,-11,506.47);pose(p,-12.4,506.47)
    # In a frozen capture the old peer can still be present at the garage.
    # Drive both normal send loops until each sees the other at the shop,
    # including interpolation and the 115 ms proximity scan.
    deadline=time.monotonic()+9
    nearby='''()=>{walk.tick(.15);const [x,y,z]=walk.state().pos;
      return walk.room().peers.some(q=>q[3]&&!q[6]&&
        Math.hypot(q[4][0]-x,q[4][1]-y,q[4][2]-z)<3.5)}'''
    while time.monotonic()<deadline:
        b_ready=b.evaluate(nearby)
        p_ready=p.evaluate(nearby)
        if b_ready and p_ready and p.evaluate("walk.activity().action==='gift'"):break
        p.wait_for_timeout(75)
    else:raise AssertionError('Both players must be on foot and in gift range at the shop')
    check(p,"walk.activity().action==='gift'")
    k.press('e')
    b.wait_for_function('walk.activity().buff>88')
    p.wait_for_function('walk.activity().food[2]===0')
    print('PASS private-room pottery and shared buff receipt',flush=True)

def race(p,b):
    k=p.keyboard
    k.press('i');p.click('#runToggle');advance(p)
    check(p,'walk.play().racing && walk.activity().loan.index===0')
    k.press('7');advance(p)
    check(p,'!walk.play().racing')
    k.press('i');p.click('#runToggle');advance(p)
    snap(p,'race')
    # The capture camera skips long approach paths. Take the real lift from 2F.
    pose(p,-165.62,-210.5,3.14159,5.3)
    for code,t in [('e',1.2),('e',2.6),('3',8)]:
        k.press(code);advance(p,t)
    check(p,'walk.activity().access===2')
    pose(p,-159.7,-200.63,0,9.8);k.press('e');advance(p)
    check(p,'walk.play().splits.length===1')
    pose(p,-106.75,-138.65,-1.5708);k.press('e');advance(p)
    check(p,'walk.play().splits.length===2&&walk.activity().screen')
    pose(p,10.4,491.3,3.14);advance(p)
    pose(p,-11.3,490.55);k.press('e');advance(p)
    pose(p,-6.4,498.27);k.press('e');advance(p)
    check(p,'walk.play().splits.length===3&&!walk.play().racing')
    b.wait_for_function('walk.play().best!==null')
    print('PASS timer, transfer cancellation, real lift, all three splits, room notification',flush=True)

def launch(pw):
    return pw.chromium.launch(channel='chrome',headless=True,args=[
     '--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader',
     '--disable-renderer-backgrounding','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows'])

if __name__=='__main__':
    with sync_playwright() as pw:
        browser=launch(pw)
        url=next((a for a in sys.argv if a.startswith('http')),'http://127.0.0.1:5179/')
        p=enter(browser,url);b=enter(browser,url,'boy')
        two(p,b)
        test(p,b)
        social(p,b)
        race(p,b)
        assert not errors,errors[:3]
        browser.close()
