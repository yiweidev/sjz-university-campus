"""Exercise the offline overlay, point selector, zoom and ruler without web requests."""
from pathlib import Path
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
    browser.close()
    assert count == 38 and not errors and not external, (count, errors, external)
    print('PASS offline atlas')
