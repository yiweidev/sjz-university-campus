"""Local multiplayer regression against the built home page. Requires Chrome and Playwright."""
import json
import math
import os
from pathlib import Path
import re
import socket
import subprocess
import time
from urllib.request import urlopen

from playwright.sync_api import expect, sync_playwright


ROOT = Path(__file__).resolve().parents[1]
QA = ROOT / 'qa'
expect.set_options(timeout=15000)


def health(url):
    with urlopen(url + '/healthz', timeout=2) as reply:
        return json.load(reply)


def enter(browser, url, name, student, errors, mobile=False):
    page = browser.new_page(viewport=dict(width=844, height=390) if mobile
                            else dict(width=1180, height=700),
                            is_mobile=mobile, has_touch=mobile)
    page.set_default_timeout(30000)
    page.on('pageerror', lambda err: errors.append(f'{name}: {err}'))
    # Inspect the actual avatar and position sent to the server. No capture
    # mode, seeded localStorage, forced clicks or changes to game state.
    sent = []

    def observe(payload):
        data = json.loads(payload)
        if isinstance(data, list):
            sent[:] = [data]

    page.on('websocket', lambda ws: ws.on('framesent', observe))
    page.goto(url + '/', timeout=90000)
    page.wait_for_function('window.sjReady === true', timeout=90000)
    expect(page.locator('#arrival')).to_be_visible()
    page.click(f'[data-student="{student}"]')
    page.fill('#nickname', name)
    page.check('#eyes')
    page.click('#beginTrip')
    expect(page.locator('#arrival')).to_be_hidden()
    expect(page.locator('#meet.online')).to_be_visible()
    expect(page.locator('#viewW span')).to_have_text('第三人称')
    # The connection badge can arrive before Chrome reports the first frame.
    for _ in range(50):
        if sent:
            break
        page.wait_for_timeout(20)
    assert sent and sent[0][5] == student, (name, sent)
    return page, sent


def members(page, count, private=False):
    label = '好友房' if private else '大厅'
    expect(page.locator('#meet.online span')).to_have_text(f'{label} · {count} 人')
    expect(page.locator('.peerTag')).to_have_count(count - 1)


def join(page, code):
    page.click('#meet')
    page.fill('#roomCode', code)
    page.click('#joinRoom button')


def ride(a, b, passenger, driver):
    b.keyboard.press('b')
    offer = a.locator('#seatOffer')
    expect(offer).to_have_text('搭乘 阿林 · F')
    a.keyboard.press('f')
    expect(offer).to_have_text('下后座 · F')
    expect(b.locator('.peerTag')).to_have_text('小石 · 后座')
    start = passenger[0][:3]
    a.keyboard.press('v')
    a.mouse.move(382, 295)
    a.mouse.down()
    a.mouse.move(660, 295, steps=6)
    a.mouse.up()
    b.keyboard.down('w')
    try:
        a.wait_for_function('Number(document.querySelector("#speed").textContent) >= 12')
        a.screenshot(path=QA / 'tandem5-test.jpg', quality=96)
    finally:
        b.keyboard.up('w')
    b.keyboard.down('Space')
    try:
        for page in (b, a):
            expect(page.locator('#speed')).to_have_text('0')
    finally:
        b.keyboard.up('Space')
    expect(offer).to_have_text('下后座 · F')
    # The speed labels update per render, network positions at a lower rate.
    for _ in range(100):
        if math.dist(driver[0][:3], passenger[0][:3]) < .1:
            break
        a.wait_for_timeout(20)
    assert math.dist(start, passenger[0][:3]) > 1, (start, passenger)
    assert math.dist(driver[0][:3], passenger[0][:3]) < .1, (driver, passenger)
    a.keyboard.press('f')
    expect(b.locator('.peerTag')).to_have_text('小石')
    expect(offer).to_have_text('搭乘 阿林 · F')
    offer.click()
    expect(offer).to_have_text('下后座 · F')
    expect(b.locator('.peerTag')).to_have_text('小石 · 后座')
    b.keyboard.press('b')
    expect(b.locator('#rideW span')).to_have_text('召唤单车')
    expect(a.locator('#rideW span')).to_have_text('召唤单车')
    expect(offer).to_be_hidden()
    expect(b.locator('.peerTag')).to_have_text('小石')
    # Switching campus with a passenger must also free the seat.
    b.keyboard.press('b')
    expect(offer).to_be_visible()
    expect(offer).to_have_text('搭乘 阿林 · F')
    a.keyboard.press('f')
    expect(offer).to_have_text('下后座 · F')
    expect(b.locator('.peerTag')).to_have_text('小石 · 后座')
    b.keyboard.press('n')
    expect(offer).to_be_hidden()
    expect(b.locator('#peerCount')).to_contain_text('同校区 1 人')
    b.keyboard.press('n')
    expect(a.locator('#peerCount')).to_contain_text('同校区 2 人')
    expect(b.locator('.peerTag')).to_have_text('小石')


def exercise(browser, url, errors):
    a, passenger = enter(browser, url, '小石', 0, errors)
    members(a, 1)
    b, driver = enter(browser, url, '阿林', 1, errors, mobile=True)
    for page, peer in ((a, '阿林'), (b, '小石')):
        members(page, 2)
        expect(page.locator('.peerTag')).to_have_text(peer)
    print('PASS normal entry, both characters, first person, automatic public lobby', flush=True)

    a.click('#meet')
    a.click('#makeRoom')
    invite = a.locator('#myCode')
    expect(invite).to_have_text(re.compile(r'^[A-Z2-9]{10}$'))
    code = invite.inner_text()
    members(a, 1, private=True)
    members(b, 1)
    a.click('#exitLobby')
    join(b, code.lower())
    expect(b.locator('#myCode')).to_have_text(code)
    for page in (a, b):
        members(page, 2, private=True)
    assert b.eval_on_selector('#lobby', 'el => el.scrollHeight <= el.clientHeight + 1')
    b.screenshot(path=QA / 'friends5-landscape-test.jpg')
    b.click('#exitLobby')
    print('PASS private room isolation and code join on landscape mobile', flush=True)
    ride(a, b, passenger, driver)
    print('PASS F and button boarding, synchronized motion, bike and campus release', flush=True)

    a.click('#meet')
    a.click('#returnHall')
    members(a, 1)
    members(b, 1, private=True)
    b.click('#meet')
    b.click('#returnHall')
    members(b, 2)
    join(a, code)
    expect(a.locator('#roomState')).to_contain_text('房间码不存在或已失效')
    members(a, 2)
    a.click('#exitLobby')
    print('PASS return to public, expired code rejected with original session intact', flush=True)

    # Four real WebSocket peers join the same server without four more GPU contexts.
    a.evaluate("""([x,y,z]) => {
        window.extraPlayers = ['知夏','阿南','秋禾','远山'].map((name,i) => {
            const s = new WebSocket('ws://' + location.host + '/ws');
            s.onopen = () => s.send(JSON.stringify({join:'public', name}));
            s.onmessage = e => {
                if (JSON.parse(e.data).hello)
                    s.send(JSON.stringify([x-5-i*.4,y,z+(i-1)*1.8,1.57,0,i%2,0,1,0,0]));
            };
            return s;
        });
    }""", passenger[0][:3])
    for page in (a, b):
        members(page, 6)
    assert health(url)['online'] == 6
    expect(a.locator('.peerTag', has_text='远山')).to_have_count(1)
    b.click('#meet')
    b.click('#disconnect')
    members(a, 5)
    b.click('#meet')
    b.click('#publicJoin')
    members(a, 6)
    members(b, 6)
    a.evaluate('window.extraPlayers.forEach(s => s.close())')
    members(b, 2)
    b.set_viewport_size(dict(width=390, height=844))
    b.wait_for_selector('body.turn.explore #scene')
    b.click('#tele')
    b.click('#goSouthGate')
    expect(b.locator('#warp')).to_be_hidden()
    b.set_viewport_size(dict(width=844, height=390))
    b.wait_for_selector('body.explore:not(.turn) #scene')
    b.keyboard.press('r')
    members(b, 2)
    print('PASS portrait fallback, touch teleport to south gate and landscape restore', flush=True)
    assert not errors, errors
    print('PASS six concurrent public players, disconnect and rejoin', flush=True)


def main():
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    url = f'http://127.0.0.1:{port}'
    env = {**os.environ, 'PORT': str(port), 'HOST': '127.0.0.1', 'PUBLIC_ORIGIN': ''}
    server = subprocess.Popen(['node', 'multiplayer/server.js'], cwd=ROOT, env=env)
    try:
        for _ in range(40):
            if server.poll() is not None:
                raise RuntimeError('Server exited during startup')
            try:
                info = health(url)
                assert info['ok'] and info['protocol'] == 2 and info['capacity'] is None, info
                break
            except OSError:
                time.sleep(.2)
        else:
            raise RuntimeError('Local server did not become ready')
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel='chrome', headless=True, args=[
                '--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist',
                '--disable-renderer-backgrounding', '--disable-background-timer-throttling',
                '--disable-backgrounding-occluded-windows'])
            try:
                exercise(browser, url, [])
            finally:
                browser.close()
    finally:
        server.terminate()
        server.wait(timeout=8)


if __name__ == '__main__':
    main()
