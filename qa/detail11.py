"""Walk the central axis and the new 8F gallery, then check the city LOD.

Run with Python, Playwright and Chrome. This deliberately uses W, Shift and
the real lift/stair collision scene. Camera poses are only used for close-ups.
"""
from pathlib import Path
from math import hypot, atan2, pi
import sys
from link09 import launch, enter, advance, pose, errors, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'WalkV2/qa/detail11/proof'
OUT.mkdir(exist_ok=True, parents=True)


def run(page):
    ev, k = page.evaluate, page.keyboard
    location = lambda: ev('walk.state().pos')
    ev("atlas.freeze();atlas.setLight('day')")
    hidden=page.add_style_tag(content='#walkUI,.credit{visibility:hidden!important}')

    def go(x, z, height=None, tol=.54):
        a, _, b = location()
        ev('angle=>walk.face(angle)', atan2(x-a, b-z))
        k.down('Shift')
        k.down('w')
        try:
            ev('dt=>walk.tick(dt)', hypot(x-a, z-b)/4.55)
        finally:
            k.up('w')
            k.up('Shift')
        advance(page, .66)
        p, h, q = location()
        assert hypot(x-p, z-q) < tol, ('obstructed', (x,z), (p,h,q))
        assert ev('walk.state().grounded'), ('not grounded', location())
        if height is not None:
            assert abs(h-height) < .18, (height, h, x, z)
        return h

    def frame(name, angle, pitch, light='day'):
        ev('([a,b,l])=>{atlas.setLight(l);walk.face(a,b);atlas.render()}', [angle,pitch,light])
        state=ev('atlas.state()')
        assert state['draws']>12 and state['tri']>12000, state
        if '--fast' not in sys.argv:
            page.wait_for_timeout(95)
            page.screenshot(path=OUT/(name+'.jpg'),quality=94)

    assert ev("!!document.querySelector('#load')&&!!document.querySelector('#arrival')")
    k.press('r')
    advance(page)
    x,_,z=location()
    assert hypot(x-201,z+223)<.73,location()
    assert ev('atlas.towerClock().hands')==2
    assert 0<=ev('atlas.towerClock().minute')<720
    assert ev('atlas.landscape().managed')>100
    assert ev('atlas.facades().total')>=18
    assert not ev('atlas.fountain().visible')
    frame('east',-pi/2,-.096)
    assert ev('atlas.facades().drawn')>0
    go(201,-235)
    for x in (151,101,51,1,-39):
        go(x,-235)
    print('PASS actual east spawn and unobstructed north side of ten planting beds',flush=True)
    frame('fountain',atan2(23,-12),-.118)
    f=ev('atlas.fountain()')
    assert f['visible'] and f['jets']>=70 and f['particles']>5000 and abs(f['centre'][0]+16)<.02 and abs(f['centre'][2]+223)<.02,f
    ev('atlas.time(4.1)')
    assert abs(ev('atlas.fountain().time')-4.1)<.001
    frame('fountain-night',atan2(23,-12),-.118,'night')
    assert ev('atlas.state().night')
    ev("atlas.setLight('day')")
    go(-69,-235)
    go(-82,-217)
    frame('south-library',-pi/2,-.288)
    go(-106,-217,.18)
    for flight in range(4):
        # Stop at all three landings and at the 5.3 m upper platform.
        go(-111.03-4.76*flight,-217,1.46+flight*1.28)
    go(-126,-217,5.3)
    frame('doors',-pi/2,-.12)
    go(-131.7,-217,5.3)
    print('PASS four flights from street level to the 2F glass doors',flush=True)
    page.evaluate("document.querySelector('#walkUI').style.setProperty('visibility','visible','important')")
    k.press('l')
    buttons=page.locator('#floorList button')
    assert '壁画馆' in buttons.nth(7).inner_text()
    buttons.nth(7).click()
    advance(page,.34)
    assert abs(location()[1]-32.3)<.1,location()
    ev("document.querySelector('#walkUI').style.setProperty('visibility','hidden','important')")
    go(-157.5,-210.45,32.3)
    go(-157.5,-200.61,32.3)
    go(-157.5,-191.48,32.3)
    go(-152.12,-191.48,32.3)
    frame('mural',pi/2,-.033)
    assert any(i=='s_lib_F8' and q[0]>10000 for i,q in ev('atlas.profile()'))
    print('PASS 8F gallery reached on foot from the floor selector landing',flush=True)
    pose(page,-172.99,-241.85,-pi/2,32.3,.027)
    frame('archive',-pi/2,.027)
    pose(page,147,376,0,.14,-.208)
    frame('residence',0,-.208)
    assert ev('atlas.state().tri') < 1100000
    assert ev('atlas.facades().drawn')>0
    pose(page,-36,431,pi/2,.14,0)
    frame('residence-garden',pi/2,-.038)
    ev('walk.gotoIndex(6)')
    advance(page)
    assert ev("walk.state().site==='n'") and not ev("atlas.fountain().visible")
    for name,x,z,a,pitch in [('arc',218,266,pi,-.201),('library',209,152,pi,-.21),
                            ('stone',343,145,.33,-.094),('corridor',368,121,pi/2,-.055)]:
        pose(page,198.7+x,z-2130,a,.29,pitch)
        frame('north-'+name,a,pitch)
    hidden.evaluate('el=>el.remove()')
    ev("document.querySelector('#walkUI').style.removeProperty('visibility')")
    destinations=[(23,-39,-224),(24,176,-256),(25,-36,431),(26,555.9,-2000),(27,-80,-329)]
    for idx,x,z in destinations:
        k.press('q')
        buttons=page.locator('#tripList button')
        assert buttons.count()==28
        assert 'undefined' not in page.locator('#tripList').inner_text()
        page.click(f'#tripList [data-trip="{idx}"]')
        advance(page,.22)
        a,h,b=location()
        assert hypot(a-x,b-z)<1.0 and h<.5,(idx,a,h,b)
        assert ev("walk.state().site") == ('n' if z < -1000 else 's')
    print('PASS 28 passport labels and all five new travel points',flush=True)
    assert not errors,errors[:3]
    print('PASS six residences exterior LOD, garden, north buildings, pavilion and fountain culling',flush=True)


if __name__=='__main__':
    base=next((k for k in sys.argv if k.startswith('http')),'http://127.0.0.1:5195/')
    with sync_playwright() as pw:
        browser=launch(pw)
        try:
            run(enter(browser,base,online=False))
        finally:
            browser.close()
