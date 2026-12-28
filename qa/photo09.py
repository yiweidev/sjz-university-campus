"""Real camera, local postcard downloads and the three south-library exhibits."""
from pathlib import Path
import math
import sys

out=Path(__file__).resolve().parents[1]/'WalkV2'/'qa'/'photo09'
out.mkdir(exist_ok=True,parents=True)


def test(p):
    """Run on a capture page after sjReady and atlas.freeze()."""
    ev=p.evaluate
    keys=p.keyboard
    errors=[]
    def listen(msg):
        if msg.type=='error':errors.append(msg.text[:500])
    p.on('console',listen)
    p.on('pageerror',lambda err: errors.append(str(err)))
    def state():
        return ev('walk.photo09()')
    def tick(t=.2):
        ev(f'walk.tick({t});atlas.render()')
    def pose(x,z,yaw,pitch):
        ev(f'walk.pose({x},.18,{z},{yaw},{pitch});walk.tick(.26);atlas.render()')
    def save(name):
        if '--fast' in sys.argv:return
        p.wait_for_timeout(85)
        p.screenshot(path=out/(name+'.jpg'),quality=94)
    def snap(i,title):
        assert state()['ok'],state()
        with p.expect_download(timeout=15000) as pending:
            if i==1:keys.press('x')
            else:p.click('#lensSnap09')
        download=pending.value
        assert title in download.suggested_filename,download.suggested_filename
        dest=out/(title+'.png')
        download.save_as(dest)
        assert dest.stat().st_size>15000
        assert state()['works'][i],state()
        print('PASS',title,flush=True)
    if ev('walk.state().site')!='s':
        keys.press('n')
        ev('atlas.freeze()')
    if not ev('walk.state().first'):keys.press('v')
    if not ev('walk.state().wide'):keys.press('g')
    ev("atlas.setLight('dawn')")
    if not state()['opened']:keys.press('k')
    pose(-96.3,-210.3,-math.pi/2,-.33)
    # If another test walked through the plaza first, find an approaching
    # classmate using only the visible characters and actual game animation.
    for attempt in range(45):
        if state()['ok']:break
        walkers=ev('walk.people()')
        near=next((n for n in walkers if n['id']==10),None)
        if not near:tick(.62);continue
        x,y,z=near['pos']
        dz=1.97 if math.cos(near['angle'])>0 else -1.97
        pose(-96.15,z+dz,-math.pi/2,-.315)
        tick(.55)
    save('morning');snap(0,'晨光同行')
    if ev('walk.state().wide'):keys.press('g')
    ev("atlas.setLight('sunset')")
    # Only the relocated south-west tower may earn this alternative frame.
    pose(265,-268,-1.52,-.24)
    assert not state()['ok'],state()
    pose(-58,-100,-1.52,-.24)
    assert state()['ok'],state()
    save('shangde-sunset')
    p.click('[data-shot="1"]')
    p.click('#lensJump09');ev('atlas.freeze()')
    assert abs(ev('walk.state().pos[0]')-17)<1
    # Same place and time, looking away from the sun.
    ev('walk.face(1.47,-.21)');tick()
    assert not state()['ok'],state()
    ev('walk.face(-1.66,-.215)');tick()
    save('sunset');snap(1,'逆光拾影')
    ev("atlas.setLight('day')");tick()
    assert not state()['ok'],state()
    p.click('[data-shot="2"]')
    p.click('#lensJump09');ev('atlas.freeze()')
    assert ev("walk.state().site==='n'") and state()['nearPond']
    ev("atlas.setLight('night');walk.face(-.27,.28)");tick()
    if not state()['lit']:assert not state()['ok']
    keys.press('e');tick()
    assert state()['lit'],state()
    save('lotus');snap(2,'憩园荷灯')
    keys.press('k');keys.press('n');ev("atlas.freeze();atlas.setLight('day')")
    pose(-164.26,-184,math.pi,0)
    assert sorted(state()['installed'])==[0,1,2],state()
    assert ev("""Object.values(localStorage).filter(v=>v.startsWith('data:image/jpeg;base64,')).length>=3""")
    ev("document.querySelector('#walkUI').style.visibility='hidden';atlas.render()")
    save('gallery')
    ev("document.querySelector('#walkUI').style.visibility=''")
    assert not errors,errors
    print('PASS three gold postcards mounted on the south wall of library 1F',flush=True)


if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    url=next((s for s in sys.argv if s.startswith('http')),(out.parents[2]/'dist'/'石院漫游-双人设试玩.html').as_uri())
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',headless=True,args=['--use-angle=d3d11',
            '--enable-gpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
        p=browser.new_page(viewport={'width':1440,'height':810})
        p.set_default_timeout(8000)
        p.goto(url+'?capture=1&view=first',timeout=90000)
        p.wait_for_function('window.sjReady===true',timeout=95000)
        p.evaluate('atlas.freeze()')
        test(p)
        browser.close()
