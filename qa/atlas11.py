"""Exercise the offline overlay, point selector, zoom and ruler without web requests."""
from pathlib import Path
import csv, json, math
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'WalkV2/qa/geo11'
OUT.mkdir(exist_ok=True, parents=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome', headless=True)
    page = browser.new_page(viewport={'width': 1360, 'height': 940})
    errors, external = [], []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.on('request', lambda r: external.append(r.url) if r.url.startswith('http') else None)
    page.goto((ROOT / 'dist/石院漫游-双校区实景校准图.html').as_uri())
    count = 0
    for site in 'sn':
        page.click('#' + site)
        page.wait_for_timeout(300)
        n = page.locator('#layer-marker circle').count()
        count += n
        assert n > 4 and page.locator('#picker option').count() == n + 1
        page.screenshot(path=str(OUT / f'map-{site}.jpg'), quality=89)
        page.select_option('#picker', index=3)
        detail = page.locator('#detail').inner_text()
        assert detail and page.locator('#layer-model path').count() > 4
        page.click('#adjust')
        rect=page.locator('#view').bounding_box()
        page.mouse.click(rect['x']+rect['width']*.57,rect['y']+rect['height']*.49)
        assert page.locator('#review circle').count()==1
        assert '合计' in page.locator('#result').inner_text()
        page.click('#reset')
        page.uncheck('#model')
        assert not page.locator('#layer-model').is_visible()
        page.check('#model')
        page.click('#zoom')
        page.click('#ruler')
        scale = page.locator('#view').evaluate('v=>v.getScreenCTM().a')
        page.mouse.click(754, 414)
        page.mouse.click(754, 592)
        distance = float(page.locator('#read').inner_text().split()[0])
        assert abs(distance - 178 / scale) < .11
        page.click('#clear')
        assert page.locator('#tape circle').count() == 0
        page.click('#ruler')
        print(site, n, detail[:34], distance)
    with page.expect_download() as file:
        page.click('#downloadFixes')
    doc=json.loads(Path(file.value.path()).read_text('utf8'))
    assert doc['version']=='1.1'
    assert [row['site'] for row in doc['notes']]==['s','n']
    for m in doc['notes']:
        assert abs(math.dist(m['reference'],m['anchor'])-m['offset'])<.009
    page.select_option('#picker',index=3)
    page.click('#undoFix')
    assert page.locator('#review circle').count()==0
    page.click('#s')
    assert page.locator('#review circle').count()==1
    page.set_viewport_size({'width':393,'height':852})
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert page.locator('#view').bounding_box()['y']<10
    with (ROOT/'dist/石院漫游-1.1-双校区逐点核对表.csv').open('r',encoding='utf-8-sig') as f:
        rows=list(csv.reader(f))
    assert len(rows)==39 and len(set(row[1] for row in rows[1:]))==38
    print('PASS CSV, interactive offset marks for both sites, JSON, undo, and phone layout')
    browser.close()
    assert count == 38 and not errors and not external, (count, errors, external)
    print('PASS offline atlas')
