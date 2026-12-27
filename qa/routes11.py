"""Walk the extra campus gates and the separately modelled training centre."""
from math import atan2,hypot,pi
from pathlib import Path
import sys
from link09 import launch, enter, sync_playwright, errors

OUT=Path(__file__).resolve().parents[1]/'WalkV2'/'qa'/'geo11'/'routes'


def test(page):
    OUT.mkdir(exist_ok=True,parents=True)
    ev=page.evaluate
    key=page.keyboard
    def stand(n,x,z):
        key.press('q')
        button=page.locator(f'#tripList [data-trip="{n}"]')
        button.click()
        ev("atlas.freeze();atlas.setLight('day');walk.tick(.35);atlas.render()")
        s=ev('walk.state()')
        assert s['site']==('n' if z<-1000 else 's') and hypot(s['pos'][0]-x,s['pos'][2]-z)<.75,s

    def go(x,z,h=None):
        u,_,v=ev('walk.state().pos')
        ev('a=>walk.face(a)',atan2(x-u,v-z))
        key.down('Shift');key.down('w')
        try:
            ev('dt=>walk.tick(dt)',hypot(x-u,z-v)/4.55)
        finally:
            key.up('w');key.up('Shift')
        ev('walk.tick(.7);atlas.render()')
        state=ev('walk.state()')
        u,y,v=state['pos']
        assert state['grounded'] and hypot(x-u,z-v)<.48,(x,z,state)
        assert (-.01<=y<.34 if h is None else abs(y-h)<.075),(x,z,h,state)

    def shot(name,a,t=0):
        ev('([a,t])=>{walk.face(a,t);atlas.render()}',[a,t])
        if '--fast' in sys.argv:return
        hide=page.add_style_tag(content='#walkUI, .credit{visibility:hidden!important}')
        try:
            ev('atlas.render()')
            page.wait_for_timeout(160)
            page.screenshot(path=OUT/(name+'.jpg'),quality=95)
        finally:
            hide.evaluate('node=>node.remove()')

    # Compass directions and real approach paths from the navigation screen.
    for n,title,x,z,x1,z1,angle in [(19,'huai-an',-50,-502,-50,-578,0),
                                    (20,'southeast',295,317,347,317,pi/2),
                                    (21,'xiangjiang',416.2,-1603,416.2,-1560,pi),
                                    (22,'lijiang',298,-163.5,355,-163.5,pi/2)]:
        stand(n,x,z)
        shot(title,angle,-.061)
        go(x1,z1)
        shot(title+'-return',angle+pi,-.044)
        go(x,z)
        print('PASS',title,'crossing and return',flush=True)
    stand(18,485.7,-1903)
    shot('xingzhi-exterior',pi,-.255)
    go(485.7,-1890.3,.78)
    shot('xingzhi',pi,.026)
    go(485.7,-1883,.18)
    shot('xingzhi-seats',0,-.13)
    go(485.7,-1890.3,.78)
    go(485.7,-1903)
    assert not errors,errors[:3]
    print('PASS east courtyard, separate Xingzhi Hall, stepped seating and return',flush=True)


if __name__=='__main__':
    url=next((a for a in sys.argv if a.startswith('http')),'http://127.0.0.1:5191/').rstrip('/')+'/'
    with sync_playwright() as pw:
        browser=launch(pw)
        try:test(enter(browser,url,online=False))
        finally:browser.close()
