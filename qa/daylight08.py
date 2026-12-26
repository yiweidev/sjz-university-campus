"""Verify the 0.8 browser build, including sky, NPCs and local image export."""
from pathlib import Path
import sys,struct
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parents[1]
out=base/'WalkV2'/'qa'/'campus08'
out.mkdir(exist_ok=True,parents=True)

def test(p,url):
    errors=[]
    ev=p.evaluate
    k=p.keyboard
    def error(e):
        errors.append(str(e)[:700])
        if len(errors)<4:print('ERROR',errors[-1],flush=True)
    p.on('console',lambda m:error(m.text) if m.type=='error' else None)
    p.on('pageerror',error)
    p.goto(url+'?capture=1&view=first',timeout=90000)
    p.wait_for_function('window.sjReady===true',timeout=100000)
    ev('atlas.freeze()')
    def shot(key,ui=False):
        if '--fast' in sys.argv:return
        if not ui:ev("document.querySelector('#walkUI').style.visibility='hidden'")
        ev('atlas.render()')
        p.wait_for_timeout(95)
        p.screenshot(path=out/(key+'.jpg'),quality=94)
        if not ui:ev("document.querySelector('#walkUI').style.visibility=''")
    def run(t=.08):
        ev('walk.tick(%s);atlas.render()'%t)
    def pose(x,y,z,yaw,pitch):
        ev('walk.pose(%s);atlas.render()'%','.join(map(str,[x,y,z,yaw,pitch])))
    def light(key):
        ev('atlas.setLight("'+key+'")')
        assert ev('atlas.light().id')==key
    def card(name):
        with p.expect_download() as photo:
            p.click('#cardW')
        dest=out/(name+'.png')
        photo.value.save_as(dest)
        width,height=struct.unpack('>II',dest.read_bytes()[16:24])
        assert '明信片' in photo.value.suggested_filename and width>=1120 and height>650
    pose(274.25,.18,-218.5,0,.04);run(1.6)
    print('gate',ev('walk.people()'),flush=True)
    shot('hello')
    assert any(n['wave'] for n in ev('walk.people()'))
    k.press('m');p.click('#crowdW');k.press('m');run()
    assert not ev('walk.people()')
    k.press('m');p.click('#crowdW');shot('journey',True);k.press('m')
    pose(167,.18,-222,-.67,-.155);run()
    shot('day')
    for mode in ['sunset','night','dawn','cycle','day']:
        k.press('h');run()
        assert ev('atlas.light().id')==mode
        shot(mode)
    light('sunset');k.press('5');run(.3)
    shot('steps')
    pose(-89,.15,-217,-1.51,-.244);run(.2);shot('library')
    pose(114,.1,-226,-1.6,-.18);run(.2);shot('west')
    pose(10.4,.1,535,0,-.094);run(.12);shot('south')
    light('night');run();shot('southNight')
    k.press('7');run(.1)
    pose(10,.16,524,3.14,-.04);run()
    k.press('f');run(.2)
    assert ev("walk.state().photo&&!walk.people().length")
    shot('photomode',True);card('postcard')
    k.press('f');run()
    k.press('n');ev('atlas.freeze()');run(.4)
    assert ev("walk.state().site==='n'")
    shot('north')
    print('north',ev('walk.people()'),flush=True)
    p.set_viewport_size({'width':760,'height':350})
    p.click('#lightW');run()
    assert ev("atlas.light().id==='dawn'")
    shot('mobile',True);p.click('#photoW');run();shot('mobilePhoto',True)
    card('cardPhone')
    p.click('#endPhoto');run();p.click('#mapW')
    ev('atlas.freeze()');assert not ev('walk.people().length')
    p.click('#mode')
    assert ev("atlas.light().id==='cycle'")
    assert not errors,errors[:1]
    print('PASS sky presets, live cycle, greetings, hide, campus switch, mobile controls, postcard and map')

if __name__=='__main__':
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='chrome',headless=True,args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
        p=b.new_page(viewport={'width':1440,'height':810})
        p.set_default_timeout(8000)
        test(p,next((a for a in sys.argv if a.startswith('http')),(base/'dist'/'石院漫游-双人设试玩.html').as_uri()))
        b.close()
