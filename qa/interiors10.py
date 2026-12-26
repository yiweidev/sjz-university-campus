"""Walk every 1.0 indoor route from an actual passport stop, in and back out.

Run the built game under Node and pass its origin as the first argument.
Only the game clock and camera are controlled by the capture API. Movement,
collision, stairs, campus switches and doorway clearance use the normal game.
"""
from math import atan2, hypot, pi
from pathlib import Path
import sys

from link09 import enter, errors, launch, sync_playwright


OUT = Path(__file__).resolve().parents[1] / 'WalkV2' / 'qa' / 'campus10' / 'interiors'


def run(p):
    OUT.mkdir(parents=True, exist_ok=True)
    ev = p.evaluate
    key = p.keyboard
    ev('atlas.freeze(); atlas.setLight("day"); walk.tick(.18)')
    state = lambda: ev('walk.state()')

    def shot(name, yaw, pitch=0):
        ev('([a,b])=>{walk.face(a,b);atlas.render()}', [yaw, pitch])
        if '--fast' in sys.argv:
            return
        # Restoring the HUD after each shot is necessary for the next Q trip.
        ev("""() => {
            const style = document.createElement('style');
            style.id = 'interiorCapture';
            style.textContent = '#walkUI, .credit { visibility:hidden!important }';
            document.head.appendChild(style);
            atlas.render();
        }""")
        try:
            p.wait_for_timeout(130)
            p.screenshot(path=OUT / (name+'.jpg'), quality=94)
        finally:
            ev("document.getElementById('interiorCapture').remove()")

    def stop(index, x, z):
        key.press('q')
        button = p.locator(f'#tripList [data-trip="{index}"]')
        button.wait_for(state='visible')
        title = button.locator('span').inner_text().splitlines()[0]
        button.click()
        ev('atlas.freeze();walk.tick(.32);atlas.render()')
        s = state()
        u, _, v = s['pos']
        assert s['active'] and s['first'] and not s['riding'], s
        assert s['site'] == ('s' if index < 12 else 'n'), (index, s)
        assert hypot(x-u, z-v) < 1, ('passport destination', index, x, z, s)
        print('ARRIVE', index, title, s['pos'], flush=True)

    def go(x, z, y=None):
        u, _, v = state()['pos']
        ev('a=>walk.face(a)', atan2(x-u, v-z))
        key.down('w')
        key.down('Shift')
        try:
            ev('t=>walk.tick(t)', hypot(x-u, z-v)/4.55)
        finally:
            key.up('Shift')
            key.up('w')
        ev('walk.tick(.68);atlas.render()')
        s = state()
        u, h, v = s['pos']
        assert hypot(x-u, z-v) < .46, ('walk stopped short', x, z, s)
        assert s['grounded'] and not s['riding'], s
        if y is not None:
            assert abs(h-y) < .095, ('floor height', x, z, y, s)
        else:
            assert -.08 <= h < .33, ('exterior after return', s)

    for index, x, outside, entry, end in [(9, 61, 390, 376, 359), (10, 56, 445, 435, 425)]:
        stop(index, x, outside)
        name = 'dining'+str(index-8)
        go(x, outside+(8 if index == 9 else 9))
        shot(name+'-front', 0, -.26)
        go(x, entry, .511)
        shot(name+'-seats', -.77, .08)
        go(x, end, .511)
        shot(name+'-counter', .32 if index == 9 else -.61, -.045)
        go(x, outside)
        print('PASS', name, 'entrance, dining floor, counter and return', flush=True)

    stop(11, 184, 31)
    go(177, 31)
    shot('arena-front', pi/2, -.32)
    go(205, 31, 1.15)
    shot('arena-stands', 1.41, -.18)
    go(210, 31, 1.15)
    shot('arena-court', .72, -.16)
    go(220, 31, 1.158)
    shot('arena-basket', .08, -.217)
    go(184, 31)
    print('PASS arena steps, stand passage, centre circle and return', flush=True)

    stop(12, 412.7, -1828)
    go(412.7, -1846)
    shot('north-hall-front', pi, -.41)
    go(412.7, -1816, .837)
    shot('north-lobby', pi, -.13)
    go(412.7, -1809, 2.077)
    shot('north-auditorium', pi, .087)
    go(412.7, -1795, .863)
    shot('north-seating', -.25, -.115)
    go(412.7, -1809, 2.077)
    go(412.7, -1816, .837)
    go(412.7, -1828)
    print('PASS north lobby, auditorium stairs, central aisle and return', flush=True)

    stop(13, 409.7, -1973)
    shot('north-library-front', pi, -.337)
    go(409.7, -1943, .76)
    shot('north-library-lobby', pi-.81, .047)
    go(409.7, -1938.4, .76)
    shot('north-library-reading', pi, .094)
    go(409.7, -1935, .76)
    shot('north-library-shelves', pi-.908, .041)
    go(409.7, -1973)
    assert not errors, errors[:3]
    print('PASS north library, service desk, reading area and return', flush=True)
    print('PASS five Q destinations, two campuses, no console or page errors', flush=True)


if __name__ == '__main__':
    url = next((arg for arg in sys.argv if arg.startswith('http')), 'http://127.0.0.1:5190/')
    with sync_playwright() as pw:
        browser = launch(pw)
        try:
            page = enter(browser, url.rstrip('/')+'/', online=False)
            run(page)
        finally:
            browser.close()
