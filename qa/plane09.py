"""0.9 landing, lift, controls and true WebSocket relay. No mocked packets."""
import math
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
SHOTS=ROOT/'WalkV2'/'qa'/'campus09'/'planes'


def test(p,b):
    """Enter two players in the same room, freeze both, then run this probe."""
    errors=[]
    for page in (p,b):
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.on('console',lambda m: errors.append(m.text[:450]) if m.type=='error' else None)
        page.evaluate('atlas.setLight("day")')
        assert page.evaluate('walk.room().me>0')
        if page.evaluate('walk.state().site==="n"'):
            page.keyboard.press('1')
            page.keyboard.press('7')
        if page.evaluate('walk.state().riding || walk.state().aboard'):
            page.keyboard.press('b')
    def state(page):
        return page.evaluate('walk.plane()')
    def shot(page,name):
        if '--shots' not in sys.argv:return
        SHOTS.mkdir(exist_ok=True,parents=True)
        page.evaluate('atlas.render()')
        page.wait_for_timeout(120)
        page.screenshot(path=SHOTS/(name+'.jpg'), quality=92)
    def pose(page,x,y,z,yaw):
        page.evaluate('a=>{walk.pose(...a);walk.tick(.18);atlas.render()}',[x,y,z,yaw,0])
    def tick(page,t):
        page.evaluate('t=>walk.tick(t)',t)
    def launch(page,t=.52):
        page.keyboard.down('p')
        tick(page,t)
        assert state(page)['charging'],state(page)
        page.keyboard.up('p')
        tick(page,.25)
        assert state(page)['flying'] and state(page)['tail'],state(page)
    def finish(page):
        # No skipped collision checks. Process fixed timesteps up to touchdown.
        page.evaluate('''()=>{for(let i=0;i<150&&walk.plane().flying;i++)walk.tick(.5);atlas.render()}''')
        result=state(page)
        assert not result['flying'] and result['landing'],result
        assert result['best']>=result['landing']['distance']
        return result['landing']
    east=math.pi/2
    # A deliberate empty strip, north of the ornamental tree island.
    pose(p,-93,.18,-228,east)
    launch(p)
    flat=finish(p)
    assert flat['sails'] and flat['distance']>24,flat
    pose(p,-126,5.30,-228,east)
    assert abs(p.evaluate('walk.state().pos[1]')-5.3)<.04
    p.keyboard.press('o')
    p.locator('#paperNote').fill('从图书馆出发，下一棒请飞过校徽！')
    note=p.locator('#paperNote').input_value()
    assert len(note)==15,note
    shot(p,'desk')
    p.locator('#savePaper').click()
    launch(p)
    p.keyboard.press('j')
    tick(p,.8)
    assert state(p)['follow']
    shot(p,'follow')
    p.keyboard.press('j')
    assert not state(p)['follow']
    high=finish(p)
    assert high['distance']>flat['distance']+20 and high['message']==note,(flat,high)
    print('Plane at same azimuth, pitch and charge',flat,high,flush=True)
    b.wait_for_function('m=>walk.plane().records.some(r=>r.message===m&&r.legs===1)',arg=note)
    pose(b,high['x'],high['y'],high['z'],east)
    assert state(b)['near'] and state(b)['near']['message']==note,state(b)
    shot(b,'relay')
    b.keyboard.press('e')
    b.wait_for_function('walk.plane().relay!==null')
    relay=state(b)['relay']
    assert relay['message']==note
    launch(b)
    second=finish(b)
    assert second['legs']==2 and second['total']>high['distance'],second
    p.wait_for_function('m=>walk.plane().records.some(r=>r.message===m&&r.legs===2)',arg=note)
    observed=next(r for r in state(p)['records'] if r['message']==note and r['legs']==2)
    assert abs(observed['total']-second['total'])<.03 and not state(b)['relay'],observed
    assert all(r['id']!=relay['id'] for r in state(p)['records'])
    assert len(state(b)['records'])<=12 and len(state(p)['records'])<=12
    # Daytime thermal above the round school emblem, and sail lamps to the east.
    pose(p,-19,.18,-223,east)
    launch(p,.47)
    wind=finish(p)
    assert wind['thermal'] and wind['sails'],wind
    # Aim through a real skylight between two slats in Shangzhi's canopy.
    pose(p,120,.18,-273,0)
    p.keyboard.press('o')
    p.locator('#paperAngle').fill('41')
    p.locator('#savePaper').click()
    launch(p,1.34)
    sky=finish(p)
    assert sky['sky'] and sky['peak']>24.27,sky
    p.keyboard.press('o')
    p.locator('#paperAngle').fill('12')
    p.locator('#savePaper').click()
    assert not errors,errors[:2]
    print('PASS platform range, J camera, note, relay, two sockets, wind gates, plaza thermal and skylight',observed,flush=True)


if __name__=='__main__':
    url=next((a for a in sys.argv if a.startswith('http')),'http://127.0.0.1:5179/')
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',headless=True,args=[
            '--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist',
            '--disable-renderer-backgrounding','--disable-background-timer-throttling'])
        pages=[]
        for i in range(2):
            page=browser.new_page(viewport={'width':1366,'height':768})
            page.on('pageerror',lambda e:print('PAGE ERROR',e,flush=True))
            page.goto(url.rstrip('/')+'/?capture=1&view=first&online=1',timeout=90000)
            page.wait_for_function('window.sjReady===true',timeout=90000)
            page.evaluate('atlas.freeze()')
            page.wait_for_function('walk.room().me>0',timeout=20000)
            pages.append(page)
        try:test(*pages)
        finally:browser.close()
