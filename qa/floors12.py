"""Open each passport entrance using the real buttons, then
walk through the doors, up BOTH flights per storey and back down to the lobby."""
import json, sys
from pathlib import Path
from math import atan2, hypot
from link09 import launch, enter, errors, sync_playwright
ROOT=Path(__file__).resolve().parents[1]
DATA=json.loads((ROOT/'data/levels12.json').read_text('utf8'))
OUT=ROOT/'WalkV2/qa/floors12/proof'
OUT.mkdir(parents=True,exist_ok=True)
# Entry coordinates in the local plan, followed by lobby centre-line.
APPROACH=dict(sz=(-16,-13.7,1.01),sx=(-16,-13.7,1.01),sd=(-17,-10,1.37),
              ta=(22.5,-6,1.04),tb=(22.5,-6,1.04),art=(5,-7,1.45),
              one=(27,-6,1.55),two=(27.5,-6,1.55),main=(13.68,-7,1.51),lib=(-13.05,-9.2,1.68))

def point(w,u,v):
    return tuple(w['origin'][a]+u*w['u'][a]+v*w['v'][a] for a in range(2))

def visit(p,w):
    key=w['key']
    ev,k=p.evaluate,p.keyboard
    def go(u,v,height=None):
        x,z=point(w,u,v)
        a,_,b=ev('walk.state().pos')
        ev('a=>walk.face(a)',atan2(x-a,b-z))
        k.down('Shift');k.down('w')
        try:ev('t=>walk.tick(t)',hypot(x-a,b-z)/4.55)
        finally:k.up('w');k.up('Shift')
        st=ev('walk.tick(.63);walk.state()')
        a,h,b=st['pos']
        def local(axis):return round((a-w['origin'][0])*w[axis][0]+(b-w['origin'][1])*w[axis][1],3)
        if '--trace' in sys.argv:print('walked to',u,v,height,'got',local('u'),local('v'),round(h,3),flush=True)
        assert hypot(x-a,z-b)<.42 and st['grounded'] and (height is None or abs(h-height)<.22),(
              'walk to',u,v,height,'stopped at',local('u'),local('v'),round(h,3),st['grounded'])
    def check(n):
        f=ev('atlas.render();atlas.floor12()')
        assert f and f['parts']>3 and f['key']==key and f['floor']==n and f['signs'],(key,n,f)
        if '--fast' not in sys.argv:
            p.screenshot(path=OUT/f'{key}-{n}.jpg',quality=90)
    u,v,aisle=(*w["portal"][:2],1.45) if "portal" in w else APPROACH[key];levels=w['levels'][:-1]
    k.press('q');p.click('#levels12')
    assert p.locator('#wings12 button').count()==len(DATA)
    p.click('[data-wing="'+key+'"]')
    ev('atlas.freeze();walk.tick(.36);atlas.render()')
    a,h,b=ev('walk.state().pos');x,z=point(w,u,v)
    assert hypot(a-x,b-z)<.73 and h<1.2, ('approach',key,(a,h,b),(x,z))
    go(u,aisle);go(-1.117,aisle,levels[0]);check(1)
    for door,center,title,kind in w['details'][0]['rooms'] if 'portal' in w else []:
        go(door,1.45,levels[0]);go(door,3.93,levels[0]);go(door,1.45,levels[0])
    go(-1.117,aisle,levels[0])
    for i in range(1,len(levels)):
        mid=(levels[i-1]+levels[i])*.5
        go(-1.117,8.14,mid);go(1.117,8.14,mid);go(1.117,1.45,levels[i]);check(i+1)
        doors=w['details'][i]['rooms']
        if doors:
            for door,center,title,kind in doors:
                go(door,1.45,levels[i]);go(door,3.93,levels[i])
                if key=='sx' and i==2 and '352' in title:
                    go(center,4.05,levels[i]);check(3);go(door,4.05,levels[i])
                go(door,1.45,levels[i])
        else:
            go(6,1.45,levels[i])
        if i<len(levels)-1:go(-1.117,1.45,levels[i])
    for i in reversed(range(1,len(levels))):
        mid=(levels[i-1]+levels[i])*.5
        go(1.117,1.45,levels[i]);go(1.117,8.14,mid);go(-1.117,8.14,mid);go(-1.117,1.45,levels[i-1])
    check(1)
    go(u,aisle);go(u,v)
    print('PASS',key,'street to',len(levels),'floors, back to street',flush=True)

def run(page):
    ev=page.evaluate
    ev("atlas.freeze();atlas.setLight('day')")
    page.keyboard.press('q')
    page.click('[data-trip="5"]');ev('atlas.freeze();walk.tick(.25);atlas.render()')
    assert ev('atlas.market12()')>1200, 'missing merchandise'
    page.keyboard.press('q');page.click('#levels12');page.click('#back12')
    assert page.locator('#tripList button').count()==28
    page.keyboard.press('Escape');ev('walk.tick(.2)')
    failures=[]
    for w in DATA:
        if '--only' in sys.argv and w['key'] not in sys.argv:continue
        try:visit(page,w)
        except AssertionError as exc:
            failures.append(w['key'])
            print('BLOCK',w['key'],str(exc),flush=True)
    assert not failures,failures
    assert ev('atlas.market12()')==0,'merchandise not culled'
    assert not errors,errors[:2]

if __name__=='__main__':
    url=next((s for s in sys.argv if s.startswith('http')),'http://127.0.0.1:5196/')
    with sync_playwright() as pw:
        browser=launch(pw)
        run(enter(browser,url,online=False))
        browser.close()
