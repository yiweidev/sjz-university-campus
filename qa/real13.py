"""Matched first-person views. Replay one camera manifest against either build."""
import json, math, sys
from pathlib import Path
from link09 import enter, launch, errors, sync_playwright, pose
ROOT=Path(__file__).resolve().parents[1]
# Coordinates in campus plan metres, target, foot height, downward radians, vertical FOV.
VIEWS=json.loads((ROOT/'data/views13.json').read_text('utf8'))
SHOTS={v['id']:v['view'] for v in VIEWS}

def touch(b,url,dest):
    p=b.new_page(viewport={'width':844,'height':390},is_mobile=True,has_touch=True)
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('console',lambda m:errors.append(m.text[:400]) if m.type=='error' else None)
    p.goto(url+'?capture=1&student=boy&view=first',timeout=105000)
    p.wait_for_function("window.sjReady===true",timeout=120000)
    ev=p.evaluate
    ev('atlas.freeze()')
    p.tap('#play09')
    assert '1.4' in p.locator('#playPanel').inner_text()
    p.tap('#playBack')
    for key in ['sky','ring','night','n-lib','sx352','n-wing']+[v['id'] for v in VIEWS if v.get('wing')]:
        p.tap('#passport');p.tap('#views13')
        if key=='sky':p.screenshot(path=dest/'phone-menu.jpg',quality=91)
        assert ev('document.documentElement.scrollWidth<=innerWidth')
        p.tap('[data-view13="'+key+'"]')
        ev('walk.tick(.25);atlas.render()')
        s=ev('walk.state()')
        assert s['framing'] and s['first'] and s['grounded']
        assert s['site']==('n' if key.startswith('n-') else 's')
        print('PASS touch',key,s['pos'],flush=True)
    assert not errors,errors[:3]
    p.close()

def capture(url,dest,selected):
    dest.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw:
        b=launch(pw)
        if '--touch' in sys.argv:
            touch(b,url,dest.parent);b.close();return
        if '--before' in sys.argv:
            # Reconstruct the previous release from Git. The only injected
            # call exposes camera FOV in its existing capture-only probe.
            import subprocess
            def old(file):
                return subprocess.check_output(['git','show','13e0459d9515b4de90bff72640cf3227368550fa:'+file],cwd=ROOT)
            html=old('index.html').decode('utf8')
            target='face(F,Xe=0){I=F,O=Xe,Oe(0,0)}'
            assert html.count(target)==1
            html=html.replace(target,'lens(f){t.fov=f;t.updateProjectionMatrix()},'+target)
            previous=old('assets-v5/mapdata-16e74b9634aa.bin')
            chrome=b
            class Playback:
                def new_page(self,**kw):
                    p=chrome.new_page(**kw)
                    p.route('**/?capture=*',lambda r:r.fulfill(body=html,content_type='text/html; charset=utf-8'))
                    p.route('**/mapdata-16e74b9634aa.bin*',lambda r:r.fulfill(body=previous,content_type='application/octet-stream'))
                    return p
            p=enter(Playback(),url,online=False)
        else:p=enter(b,url,online=False)
        ev=p.evaluate
        p.add_style_tag(content='body.clean13 #walkUI,body.clean13 #walkUI *,body.clean13 .credit{visibility:hidden!important}')
        ev('atlas.setLabels(false)')
        positions={}
        for key,(x,y,X,Y,z,tilt,fov) in SHOTS.items():
            if '--before' in sys.argv and key not in list(SHOTS)[:14]:continue
            if selected and key not in selected:continue
            north=key.startswith('n-')
            ox,oy=(198.7,-2130) if north else (-400,-600)
            if '--before' in sys.argv:
                if north and ev("walk.state().site!=='n'"):ev('walk.gotoIndex(6);atlas.freeze()')
                pose(p,x+ox,y+oy,math.atan2(X-x,y-Y),z,tilt)
                ev("([f,l])=>{atlas.setLight(l);walk.lens(f);atlas.render()}",[fov,'night' if key=='night' else 'day'])
            else:
                ev("document.body.classList.remove('clean13')")
                p.keyboard.press('q')
                p.click('#views13')
                assert p.locator('[data-view13]').count()==len(SHOTS)
                if key=='ring':
                    p.screenshot(path=dest.parent/'passport13.jpg',quality=92)
                p.click('[data-view13="'+key+'"]')
                ev('walk.tick(.25);atlas.render()')
                s=ev('walk.state()')
                assert s['framing'] and s['fov']==fov and s['first'] and s['grounded'],(key,s)
                assert abs(s['yaw']-math.atan2(X-x,y-Y))<.001 and abs(s['pitch']-tilt)<.001
                assert ev('atlas.light().id')==('night' if key=='night' else 'day')
            ev("document.body.classList.add('clean13');atlas.render()")
            p.wait_for_timeout(120)
            pos=ev('walk.state().pos')
            assert abs(pos[0]-x-ox)<.3 and abs(pos[2]-y-oy)<.3,(key,pos)
            if '--before' not in sys.argv:
                room=ev('atlas.room13()')
                expected={'ring':(1,2),'sky':(2,1)}.get(key,(0,0))
                assert (room['room'],room['panels'])==expected and room['visual'],(key,room)
                record=next(v for v in VIEWS if v['id']==key)
                if record.get('wing'):
                    actual=ev('atlas.floor12()')
                    assert actual and actual['key']==record['wing'] and actual['floor']==record['storey'] and actual['signs'],(key,actual)
                if expected[0]:
                    actual=ev('atlas.floor12()')
                    assert actual['key']=='one' and actual['floor']==expected[0] and actual['signs'],actual
            positions[key]=pos
            p.screenshot(path=dest/(key+'.jpg'),quality=94)
            print(key,*[round(q,2) for q in pos],flush=True)
        if '--before' not in sys.argv:
            p.keyboard.down('w');ev('walk.tick(.25);atlas.render()');p.keyboard.up('w')
            assert ev('!walk.state().framing&&walk.state().fov===(walk.state().wide?83:66)')
        (dest/'cameras.json').write_text(json.dumps(positions,indent=2),'utf8')
        assert not errors,errors[:3]
        b.close()
if __name__=='__main__':
    capture(next((x for x in sys.argv if x.startswith('http')),'http://127.0.0.1:5197/'),
            ROOT/('WalkV2/qa/real13/before' if '--before' in sys.argv else 'WalkV2/qa/real14/after'),
            set(sys.argv[1:]).intersection(SHOTS))
