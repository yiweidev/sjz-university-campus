"""Walk the tea counter, check item boundaries and verify local rendering budgets."""
from math import atan2, hypot
import sys
from link09 import enter, launch, errors, sync_playwright, advance, pose


def test(p):
    ev, k = p.evaluate, p.keyboard
    def go(x, z):
        a, _, b = ev("walk.state().pos")
        ev("a=>walk.face(a)", atan2(x-a,b-z))
        k.down('Shift')
        k.down('w')
        try:
            ev("t=>walk.tick(t)", hypot(x-a,b-z)/4.55)
        finally:
            k.up('w')
            k.up('Shift')
        advance(p,.63)
        a, _, b = ev('walk.state().pos')
        assert hypot(a-x,b-z)<.44 and ev('walk.state().grounded'), (x,z,a,b)
    def view(key):
        k.press('q')
        p.click('#views13')
        p.click(f'[data-view13="{key}"]')
        advance(p,.5)
        budget=ev("atlas.levelBudget()")
        info=ev("atlas.state()")
        print(key,budget,info['tri'],'triangles',info['draws'],'draws', flush=True)
        if '--timing' in sys.argv:
            result=ev('''async()=>{
                atlas.freeze(false);
                const samples=[];
                for(let n=0;n<=72;n++)samples.push(await new Promise(requestAnimationFrame));
                atlas.freeze();
                const dt=samples.slice(13).map((t,i)=>t-samples[i+12]).sort((a,b)=>a-b);
                return [Math.round(60000/dt.reduce((a,b)=>a+b)),dt[29].toFixed(1),dt[56].toFixed(1)];
            }''')
            print('Chrome 1400x800, mean FPS, median / p95 ms',result,flush=True)
        if key=='east':
            assert budget['textures']==0 and budget['bytes']==0
        else:
            assert 0<budget['textures']<=3 and budget['visible']<10
        return budget

    ev('atlas.freeze()')
    k.press('q')
    p.click('#levels12')
    p.click('[data-wing="tea"]')
    advance(p,.6)
    go(207,498.5)
    go(209.58,496.15)
    act=lambda:ev("walk.activity()")
    assert not act()['teaOrder'] and act()['action']!='take14'
    go(207,498.5)
    go(204.42,496.15)
    assert act()['action']=='order14',act()
    k.press('e')
    advance(p)
    assert act()['teaOrder'] and act()['food'][2]==0
    go(209.58,496.15)
    assert act()['action']=='take14',act()
    k.press('e')
    advance(p)
    assert act()['food'][2]==1 and not act()['teaOrder']
    print('PASS walked into tea shop, no pickup before ordering, order → pickup → pocket',flush=True)

    pose(p,74.594,-309.37,y=7.83)
    go(67.44,-309.60)
    go(67.44,-313.9)
    assert ev('atlas.floor12().key==="sz" && atlas.floor12().floor===3')
    print('PASS walked from gallery doorway into dome',flush=True)
    for key in ['planet','n-micro','n-dorm','foyer','tea','east']:
        view(key)
    assert act()['food'][2]==1
    p.click('[data-slot="2"]')
    p.click('#use09')
    advance(p)
    assert act()['buff']>89 and act()['food'][2]==0
    print('PASS carried drink across campuses, 90 s buff, distant floor textures released')
    assert not errors,errors[:2]

if __name__=='__main__':
    url=next((s for s in sys.argv if s.startswith('http')),'http://127.0.0.1:5197/')
    with sync_playwright() as pw:
        browser=launch(pw)
        test(enter(browser,url,online=False))
        browser.close()
