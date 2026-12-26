"""Walk the actual final map, earn seven stamps and check mobile layout."""
from lift07 import root, shots
from playwright.sync_api import sync_playwright
import math
import sys

def run(p, base):
    errors=[]
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.goto(base+'?capture=1&view=first',timeout=90000)
    ev=p.evaluate
    p.wait_for_function('window.sjReady===true',timeout=90000)
    ev('atlas.freeze()')
    k=p.keyboard
    state=lambda:ev('walk.activity()')
    pos=lambda:ev('walk.state().pos')
    def tick(t=.13):
        ev('walk.tick(%s);atlas.render()'%t)
    def shot(name, clear=False):
        if '--fast' in sys.argv:return
        if clear: ev("document.getElementById('walkUI').style.visibility='hidden';atlas.render()")
        p.wait_for_timeout(120)
        p.screenshot(path=shots/(name+'.jpg'),quality=93)
        if clear: ev("document.getElementById('walkUI').style.visibility=''")
    def go(x,z):
        now=pos()
        dx,dz=x-now[0],z-now[2]
        ev('walk.face(%s)'%math.atan2(dx,-dz))
        k.down('w');k.down('Shift')
        tick(math.hypot(dx,dz)/4.55)
        k.up('w');k.up('Shift')
        tick(.7)
        print('target',x,z,'actual',pos(),state(),flush=True)
        assert math.hypot(x-pos()[0],z-pos()[2])<1.4
    def travel(i):
        k.press('q')
        p.locator('#tripList button').nth(i).click()
        ev('atlas.freeze()');tick(.2)
        print('start',i,pos(),flush=True)
        shot('front'+str(i),True)
    for i,point in enumerate([(112,-305),(112,-140),(229,-302),(121,-417),(10.4,491.3)]):
        travel(i)
        go(*point)
        assert state()['current']==i
        shot('activity'+str(i))
        k.press('e')
        if i<3:
            if i==0:
                p.locator('#answers07 button').first.click()
                assert ev("document.querySelector('#try07').innerText.length>0")
            p.locator('#answers07 button').nth([1,0,2][i]).click()
        if i==3:
            assert p.locator('#potBox svg').bounding_box()['width']>=120
            shot('pot')
            for j in range(3):
                p.wait_for_function("""j=>{const b=document.querySelector('#band07 b'), i=document.querySelector('#band07 i');
                    if(Math.abs(parseFloat(i.style.left)-[21,56,34][j])<.01 && Math.abs(parseFloat(b.style.left)-parseFloat(i.style.left)-14)<9){
                     document.querySelector('#shape07').click();return true}return false}""",arg=j)
        assert i in state()['scores'],state()
        p.click('#closeRecess')
    travel(5)
    for i,point in enumerate([(-11.3,494.6),(-11.3,492.2),(-11.3,490.55),(-6.4,498.2)]):
        if i==3:go(-11.3,498.2)
        go(*point)
        assert state()['spot']==i
        if i in (0,3):shot('shop'+str(i))
        k.press('e');tick()
    assert 5 in state()['scores'],state()
    p.click('#closeRecess')
    travel(6)
    k.press('l');p.locator('#floorList button').nth(1).click();tick(.25)
    for key,t in [('e',1.2),('e',2.6),('8',13)]:
        k.press(key);tick(t)
    assert sorted(state()['scores'])==list(range(7)),state()
    p.set_viewport_size({'width':780,'height':360})
    p.click('#passport')
    assert p.locator('.medal07').is_visible()
    shot('passport-mobile')
    p.set_viewport_size({'width':1440,'height':810})
    shot('passport')
    p.click('#closeRecess')
    assert len(ev("JSON.parse(localStorage.getItem('sjzc-recess-07'))"))==7
    if '--fast' not in sys.argv:
        for name,coords in [('shangzhi',(167,.18,-222,-.67,-.155)),
                           ('shangxue',(166,.18,-228,-2.52,-.139)),
                           ('shangde',(217,.18,-249,.37,-.151)),
                           ('training',(121,.18,-394,0,-.52)),
                           ('computer',(105,.18,-137,math.pi,.08)),('hall',(253,1.18,-287,0,0)),('pottery',(117,.18,-419,-2.63,.1)),('shop',(-11.3,.18,498.6,0,.07)),('gate',(10.4,.18,506.4,0,-.054)),('storefront',(-6.7,.18,511.3,-.38,-.196))]:
            ev('walk.pose(%s);atlas.render()'%','.join(map(str,coords)))
            shot(name,True)
    assert not errors,errors
    print('PASS four buildings, south gate, snacks, lift, seven local stamps and mobile passport')

if __name__=='__main__':
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='chrome',headless=True,args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
        p=b.new_page(viewport={'width':1440,'height':810})
        p.set_default_timeout(7000)
        run(p,next((a for a in sys.argv if a.startswith('http')),(root/'dist'/'石院漫游-双人设试玩.html').as_uri()))
        b.close()
