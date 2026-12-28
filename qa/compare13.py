"""Review all references and game frames offline, including narrow screens."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
root=Path(__file__).resolve().parents[1]
out=root/'WalkV2/qa/real13'
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',headless=True)
    p=b.new_page(viewport={'width':1440,'height':980})
    failed=[];external=[]
    p.on('request',lambda r:external.append(r.url) if r.url.startswith('http') else None)
    p.on('requestfailed',lambda r:failed.append(r.url.split('/')[-1]))
    p.on('pageerror',lambda e:failed.append(str(e)))
    p.goto((root/'dist/石院漫游-1.3-实景对照.html').as_uri())
    assert p.locator('#rail button').count()==p.locator('#ledger tr').count()==14
    for i in range(14):
        p.select_option('#pick',value=str(i))
        p.evaluate('''async()=>{for(const id of ['old','new','ref']){
          const im=document.getElementById(id);if(!im.hasAttribute('src'))continue;
          await im.decode();if(!im.naturalWidth)throw Error('Missing image '+id)
        }}''')
        if '--require-refs' in sys.argv:assert not p.is_visible('#missing')
        if i in (10,11):
            if not p.is_visible('#missing'):assert p.locator('#reference svg polygon').count()>0
        if i in (0,1,3,5,10):
            p.wait_for_timeout(140)
            p.screenshot(path=out/('viewer-'+str(i)+'.jpg'),quality=88)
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
    print('PASS 14 locations, paired captures, slider, mobile, offline only')
    b.close()
