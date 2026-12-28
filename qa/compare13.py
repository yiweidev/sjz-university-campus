"""Review all references and game frames offline, including narrow screens."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
root=Path(__file__).resolve().parents[1]
version='1.4' if '--v14' in sys.argv else '1.3'
count=29 if version=='1.4' else 14
out=root/'WalkV2/qa'/('real'+version.replace('.',''))
out.mkdir(exist_ok=True,parents=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',headless=True)
    p=b.new_page(viewport={'width':1440,'height':980})
    failed=[];external=[]
    p.on('request',lambda r:external.append(r.url) if r.url.startswith('http') else None)
    p.on('requestfailed',lambda r:failed.append(r.url.split('/')[-1]))
    p.on('pageerror',lambda e:failed.append(str(e)))
    p.goto((root/f'dist/石院漫游-{version}-实景对照.html').as_uri())
    assert p.locator('#rail button').count()==count and p.locator('#ledger tr').count()==14
    for i in range(count):
        p.select_option('#pick',value=str(i))
        p.evaluate('''async()=>{for(const id of ['old','new','ref']){
          const im=document.getElementById(id);if(!im.hasAttribute('src'))continue;
          await im.decode();if(!im.naturalWidth)throw Error('Missing image '+id)
        }}''')
        if '--require-refs' in sys.argv:assert not p.is_visible('#missing')
        if i in (10,11):
            if not p.is_visible('#missing'):assert p.locator('#reference svg polygon').count()>0
        if i>=14:
            assert p.is_disabled('[data-mode=swipe]') and p.is_disabled('[data-mode=versions]')
            assert p.locator('#ref').get_attribute('src').startswith('data:image/svg+xml;')
        if i in (0,1,3,5,10,17,21,26):
            p.wait_for_timeout(140)
            p.screenshot(path=out/('viewer-'+str(i)+'.jpg'),quality=88)
    p.select_option('#pick',value='0')
    paired=p.evaluate('shots.filter(s=>s.old).length')
    if '--require-refs' in sys.argv: assert paired==14
    if paired>=2 and p.evaluate('!!shots[0].old && !!shots[1].old'):
        p.click('button[data-mode=versions]');p.click('#next')
        assert p.locator('#ref').get_attribute('src')==p.locator('#old').get_attribute('src')
        p.click('button[data-mode=swipe]')
        p.locator('#slider').focus();p.keyboard.press('ArrowRight')
        assert p.evaluate("document.querySelector('#game').style.getPropertyValue('--cut')")=='49%'
        assert not p.is_visible('#left')
        p.screenshot(path=out/'swipe.jpg',quality=88)
    p.set_viewport_size({'width':390,'height':844})
    p.click('button[data-mode=pair]');p.click('summary')
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    p.screenshot(path=out/'phone.jpg',quality=88)
    assert not external and not failed,(external,failed)
    print('PASS',count,'locations,',paired,'paired captures, mobile, offline only')
    b.close()
