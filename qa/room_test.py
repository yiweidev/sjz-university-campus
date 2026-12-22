"""Integration test. Two real WebGL pages and three background peers."""
from playwright.sync_api import sync_playwright
import subprocess,os,json,urllib.request,time,socket
from pathlib import Path
root=Path(__file__).resolve().parents[1]
qa=root/'qa'
with socket.socket() as s:
    s.bind(('127.0.0.1',0))
    port=s.getsockname()[1]
url='http://127.0.0.1:'+str(port)
proc=subprocess.Popen(['node','multiplayer/server.js'],cwd=root,env={**os.environ,'PORT':str(port),'HOST':'127.0.0.1','PUBLIC_ORIGIN':'','JOIN_CODE':'test-only-local'})
errors=[]
try:
    for i in range(40):
        if proc.poll()!=None:raise RuntimeError('server closed')
        try:
            if json.load(urllib.request.urlopen(url+'/healthz'))['ok']:break
        except OSError:time.sleep(.2)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',headless=True,args=['--enable-gpu','--use-angle=d3d11','--ignore-gpu-blocklist','--disable-renderer-backgrounding','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows'])
        def openPage(w,h,who):
            p=browser.new_page(viewport=dict(width=w,height=h))
            p.set_default_timeout(30000)
            p.on('pageerror',lambda err:(errors.append(str(err)),print(str(err),flush=True)))
            # The capture harness skips the intro. Pre-fill the same nickname
            # field that the normal entry dialog saves in local storage.
            p.add_init_script("localStorage.setItem('sjzc-paper-v2',JSON.stringify({nickname:'"+('小石' if who=='girl' else '阿林')+"'}))")
            p.goto(url+'/?capture=1&view=first&student='+who,timeout=90000)
            p.wait_for_function('window.sjReady && !document.querySelector("#together").hidden')
            assert p.evaluate('walk.state().first') and p.evaluate('walk.state().player')==int(who=='boy')
            return p
        def join(p):
            p.click('#meet')
            p.fill('#roomCode','test-only-local')
            p.click('#joinRoom button')
            p.wait_for_function('walk.room().me > 0')
        a=openPage(1180,700,'girl')
        a.click('#meet');a.screenshot(path=qa/'room_menu.jpg')
        a.click('#povBoy');assert a.evaluate('walk.state().player===1 && walk.state().first')
        a.keyboard.press('c');join(a)
        b=openPage(390,844,'boy')
        join(b)
        a.wait_for_function('walk.room().people===2 && walk.room().peers[0][3]')
        b.wait_for_function('walk.room().people===2')
        assert a.evaluate('walk.room().peers[0][5]')=='阿林'
        assert b.evaluate('walk.room().peers[0][5]')=='小石'
        b.keyboard.press('b')
        a.wait_for_function('walk.room().prompt.includes("阿林")')
        a.keyboard.press('f')
        a.wait_for_function('walk.room().driver===2 && walk.room().peers[0][3]')
        b.wait_for_function('walk.room().passenger===1 && walk.room().peers[0][3]')
        origin=a.evaluate('walk.state().pos[0]')
        a.wait_for_timeout(400);a.screenshot(path=qa/'room_backseat_first.jpg')
        a.keyboard.press('v')
        a.mouse.move(382,295);a.mouse.down();a.mouse.move(660,295,steps=6);a.mouse.up()
        b.keyboard.down('w')
        a.wait_for_function('walk.state().speed>2 && walk.room().driver===2')
        a.wait_for_timeout(460)
        a.screenshot(path=qa/'room_tandem.jpg',quality=96)
        b.keyboard.up('w');b.keyboard.down('Space');b.wait_for_timeout(510);b.keyboard.up('Space')
        a.wait_for_function('walk.state().speed<.5 && walk.room().driver===2')
        assert a.evaluate('walk.state().pos[0]')<origin-1
        assert a.evaluate('walk.room().peers[0][4].every((v,i)=>Math.abs(v-walk.state().pos[i])<0.01)')
        a.keyboard.press('f')
        b.wait_for_function('!walk.room().passenger')
        a.wait_for_function('!walk.room().driver && walk.room().prompt.includes("阿林")')
        a.screenshot(path=qa/'room_ride.jpg')
        b.screenshot(path=qa/'room_mobile.jpg')
        a.click('#seatOffer')
        b.wait_for_function('walk.room().passenger===1')
        b.keyboard.press('b')
        a.wait_for_function('!walk.room().driver && !walk.room().peers[0][2]')
        b.keyboard.press('b')
        a.wait_for_function('walk.room().prompt.includes("阿林")')
        a.keyboard.press('f')
        b.wait_for_function('walk.room().passenger===1')
        b.keyboard.press('n')
        a.wait_for_function('!walk.room().driver && walk.room().peers[0][1]===1 && !walk.room().peers[0][3]')
        assert a.evaluate('walk.state().site')=='s'
        a.keyboard.press('r');a.keyboard.press('v')
        b.keyboard.press('n')
        a.wait_for_function('walk.room().peers[0][1]===0')
        if not b.evaluate('walk.state().riding'):b.keyboard.press('b')
        b.keyboard.down('w');b.wait_for_timeout(950);b.keyboard.up('w')
        a.evaluate("""()=>{window.peers=Array.from({length:3},(_,i)=>{
           const s=new WebSocket('ws://'+location.host+'/ws');
           s.onopen=()=>s.send(JSON.stringify({join:'test-only-local',name:['知夏','阿南','秋禾'][i]}));
           s.onmessage=e=>{if(JSON.parse(e.data).hello){
              const [x,y,z]=walk.state().pos;
              s.send(JSON.stringify([x-5-i*.4,y,z+(i-1)*1.8,1.57,0,i%2,+(i===1),1,0,0]))}};
           return s;});}""")
        a.wait_for_function('walk.room().people===5 && walk.room().peers.every(p=>p[3])')
        a.wait_for_timeout(600)
        a.screenshot(path=qa/'room_5.jpg',quality=94)
        print('5 peers',a.evaluate('walk.room()'),flush=True)
        assert a.evaluate("""()=>new Promise(resolve=>{const ws=new WebSocket('ws://'+location.host+'/ws');
           ws.onopen=()=>ws.send(JSON.stringify({join:'test-only-local'}));
           ws.onclose=e=>resolve(e.code)})""")==4002
        b.click('#meet');b.click('#disconnect')
        a.wait_for_function('walk.room().people===4')
        join(b);a.wait_for_function('walk.room().people===5')
        a.click('#mapW')
        b.wait_for_function('walk.room().people===4')
        assert not errors
        browser.close()
        print('PASS 2 Chrome scenes, 3 additional clients, nicknames, F and tap boarding, seat tracking, campus release, full room and rejoin')
finally:
    proc.terminate();proc.wait(timeout=8)
