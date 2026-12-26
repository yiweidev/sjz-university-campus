import test from 'node:test';
import assert from 'node:assert/strict';
import { once } from 'node:events';
import { randomBytes } from 'node:crypto';
import { mkdtemp, mkdir, writeFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join as pathJoin } from 'node:path';
import { fileURLToPath } from 'node:url';
import { WebSocket } from 'ws';
import { startServer } from './server.js';

const code = 'public';
const frame = [410.1, 0.12, -1976, 1.6, 2.15, 1, 1, 1, -0.4, 1];
async function fixture(t, extra = {}) {
  const room = await startServer({
    PORT:0, INDEX_FILE:fileURLToPath(new URL('./package.json',import.meta.url)), ...extra
  });
  t.after(() => room.close());
  const origin = 'http://127.0.0.1:' + room.server.address().port;
  const endpoint = origin.replace('http:', 'ws:');
  const open = (path = '/ws', claimedOrigin = origin, headers = {}) => {
    const socket = new WebSocket(endpoint + path, { origin:claimedOrigin, headers });
    socket.on('error', () => {});
    return socket;
  };
  async function join(value = code, name) {
    const ws = open();
    await once(ws, 'open');
    ws.send(JSON.stringify({join:value,name}));
    return ws;
  }
  const health = () => fetch(origin + '/healthz').then(r => r.json());
  return { origin, open, join, health };
}

const get = async ws => JSON.parse((await once(ws, 'message'))[0].toString());
async function snapshot(ws, count) {
  for (let i=0;i<8;i++) {
    const value = await get(ws);
    if (value.players.length === count) return value.players;
  }
  assert.fail('Did not receive expected snapshot');
}

test('Only one static HTML, ETag and health are accessible over HTTP', {timeout:4000}, async t => {
  const { origin, health } = await fixture(t);
  assert.deepEqual(await health(), {ok:true, capacity:null, online:0, protocol:2});
  const res = await fetch(origin + '/?capture=1');
  assert.match(res.headers.get('content-type'), /text\/html/);
  assert.equal((await res.json()).name, 'campus-walk-multiplayer');
  const headers = {'If-None-Match':res.headers.get('etag')};
  assert.equal((await fetch(origin + '/index.html', { headers })).status, 304);
  assert.equal((await fetch(origin, {method:'HEAD'})).status,200);
  assert.equal((await fetch(origin, {method:'POST'})).status,405);
  for (const path of ['/server.js','/.env','/ws','/index.html%2f..%2fpackage.json'])
    assert.equal((await fetch(origin + path)).status,404);
});

test('Require HTTPS public origin and deny unauthorised origins or query credentials', {timeout:4000}, async t => {
  await assert.rejects(startServer({HOST:'0.0.0.0',PORT:0}), /PUBLIC_ORIGIN/);
  await assert.rejects(startServer({HOST:'0.0.0.0',PORT:0,PUBLIC_ORIGIN:'http://test.invalid'}), /PUBLIC_ORIGIN/);
  const { open } = await fixture(t);
  const denied = open('/ws', 'http://other.invalid');
  assert.equal((await once(denied,'unexpected-response'))[1].statusCode,403);
  const path = open('/ws?x=1');
  assert.equal((await once(path,'unexpected-response'))[1].statusCode,404);
  const secure = await fixture(t,{PUBLIC_ORIGIN:'https://test.invalid'});
  const allowed = secure.open('/ws', 'https://test.invalid', {Host:'test.invalid'});
  await once(allowed,'open');
  allowed.send(JSON.stringify({join:code}));
  assert.deepEqual(await get(allowed),{hello:1,room:''});
});

test('Sixth player joins the lobby, positions update and released IDs can be used again', {timeout:6000}, async t => {
  const { join, health } = await fixture(t);
  const bad = await join('incorrect');
  assert.equal((await once(bad,'close'))[0],4001);
  const players = new Map();
  await Promise.all(Array.from({length:5}, async () => {
    const ws = await join();
    const { hello:id } = await get(ws);
    players.set(id,ws);
    ws.send(JSON.stringify([id,...frame.slice(1)]));
  }));
  assert.equal((await health()).online,5);
  assert.deepEqual([...players.keys()].sort(),[1,2,3,4,5]);
  const expected = [1,2,3,4,5].map(id => [id,id,...frame.slice(1)]);
  await Promise.all([...players.values()].map(async ws => {
    assert.deepEqual((await snapshot(ws,5)).sort((a,b)=>a[0]-b[0]),expected);
  }));
  const sixth = await join();
  assert.equal((await get(sixth)).hello,6);
  send(sixth,[6,...frame.slice(1)]);
  assert.equal((await health()).online,6);
  await snapshot(sixth,6);
  players.get(3).close();
  await once(players.get(3),'close');
  const five = await until(players.get(1),s=>s.players?.length===5&&!s.players.some(v=>v[0]===3));
  assert.equal(five.online,5);
  const next = await join();
  assert.deepEqual(await get(next),{hello:3,room:''});
  next.send(JSON.stringify(frame.with(0,3)));
  const fresh = await snapshot(players.get(1),6);
  assert.deepEqual(fresh.find(v=>v[0]===3),[3,...frame.with(0,3)]);
});

test('Malformed, out-of-bounds, binary and excessive updates cannot enter the room', {timeout:5000}, async t => {
  const { join } = await fixture(t);
  for (const bad of ['broken', JSON.stringify([]), JSON.stringify([5001,...frame.slice(1)]),
    JSON.stringify(frame.with(6,3)), JSON.stringify(frame.with(5,false)), Buffer.from('[]')]) {
    const ws = await join();
    assert.deepEqual(await get(ws), {hello:1,room:''});
    ws.send(bad);
    assert.equal((await once(ws,'close'))[0],4003);
  }
  const ws = await join();
  await get(ws);
  for (let i=0;i<64;i++) ws.send(JSON.stringify(frame));
  assert.equal((await once(ws,'close'))[0],4003);
});

test('Silent connections expire when they do not identify themselves', {timeout:8000}, async t => {
  const { open, health } = await fixture(t);
  const ws = open();
  await once(ws,'open');
  assert.equal((await health()).online,0);
  assert.equal((await once(ws,'close'))[0],4001);
  assert.equal((await health()).online,0);
});

async function until(ws, accepted) {
  for (let i=0;i<15;i++) {
    const msg=await get(ws);
    if (accepted(msg)) return msg;
  }
  assert.fail('Expected relay message not received');
}
const ride=async (ws,id) => {
  ws.send(JSON.stringify({ride:id}));
  return (await until(ws,r=>r.rideResult)).rideResult;
};
const send=(ws,v)=>ws.send(JSON.stringify(v));

// A pong follows all earlier actions on this socket, including a burst of
// replays sent in the same TCP read. Do not race individual 'message' listeners.
async function flush(ws) {
  const pong=once(ws,'pong');
  ws.ping();
  await pong;
}
async function visitor(open) {
  const ws=open(), events=[];
  ws.on('message',(raw,binary)=>{
    if (!binary) {
      const msg=JSON.parse(raw);
      if (Array.isArray(msg)) events.push(msg);
    }
  });
  await once(ws,'open');
  send(ws,{join:code,actions:9,compact:1});
  const {hello:id}=await get(ws);
  send(ws,frame);
  await flush(ws);
  return {ws,id,events};
}
const landing=(note,ref=0)=>['land',frame[9],...frame.slice(0,3),24.6,2,note,ref];

test('Only twelve landings replay. Concurrent pickups grant one relay with the original paper and note', {timeout:4000},async t=>{
  const {open}=await fixture(t);
  for (const start of [1,8]) {
    const {ws}=await visitor(open);
    for (let i=start;i<start+7;i++) send(ws,landing('签'+i));
    await flush(ws);
  }
  const pair=await Promise.all([visitor(open),visitor(open)]);
  for (const {ws,events} of pair) {
    assert.deepEqual(events.map(e=>e[1]),Array.from({length:12},(_,i)=>i+3));
    send(ws,['take',14]);
  }
  await Promise.all(pair.map(p=>flush(p.ws)));
  const winner=pair.find(p=>p.id===p.events.find(e=>e[0]==='take')?.[2]);
  assert.ok(winner);
  for (const p of pair) {
    assert.deepEqual(p.events.slice(12),[['take',14,winner.id],...(p===winner?[]:[['lost',14]])]);
  }
  send(winner.ws,landing('改签',14).with(6,0));
  await flush(winner.ws);
  assert.deepEqual(winner.events.at(-2).slice(7),[49.2,2,'签14',2]);
  assert.deepEqual(winner.events.at(-1).slice(0,3),['record',49.2,2]);
});

test('Action validation and room changes prevent fake landings and cross-room pickups', {timeout:4000},async t=>{
  const {open}=await fixture(t);
  const {ws,events}=await visitor(open);
  send(ws,landing('长'.repeat(16)));
  send(ws,landing('越界').with(2,1900));
  send(ws,landing('虚构接力',42));
  send(ws,['clay',255,256,123,0]);
  send(ws,landing('大厅'));
  await flush(ws);
  assert.deepEqual(events.slice(0,3),[['lost',0],['lost',0],['lost',42]]);
  const other=await visitor(open);
  assert.deepEqual(other.events,[events[3]]);
  send(other.ws,{create:true});
  send(other.ws,frame);
  send(other.ws,['take',1]);
  send(other.ws,landing('私房'));
  await flush(other.ws);
  assert.deepEqual(other.events[1],['lost',1]);
  assert.equal(other.events[2][9],'私房');
  assert.deepEqual((await visitor(open)).events,[events[3]]);
  assert.equal(events.length,4);
});

test('Names are short plain text. One passenger shares a moving bike, leaves, and is replaced', {timeout:6000},async t=>{
  const {join}=await fixture(t);
  const pilot=await join(code,'小苏 · A');
  assert.equal((await get(pilot)).hello,1);
  const friend=await join(code,' <李>  林\u202e航   ');
  assert.equal((await get(friend)).hello,2);
  const third=await join(code,'1234567890123456789');
  assert.equal((await get(third)).hello,3);
  const foot=frame.with(6,0).with(5,0).with(0,frame[0]+1.8);
  send(pilot,frame);
  send(friend,foot);
  send(third,foot);
  const s=await until(pilot,o=>o.players?.length===3);
  assert.deepEqual(s.names,{1:'小苏 · A',2:'李 林航',3:'123456789012'});
  assert.equal(await ride(friend,1),'ok');
  assert.equal(await ride(third,1),'full');
  assert.equal(await ride(pilot,2),'unavailable');
  const moving=frame.with(0,frame[0]+5).with(4,17).with(3,2.7);
  send(pilot,moving);
  send(friend,foot.with(0,100)); // only the driver's frame controls passenger coordinates
  const snap=await until(third,r=>r.players?.some(f=>f[0]===1&&f[5]===17));
  assert.deepEqual(snap.seats,{2:1});
  assert.deepEqual(snap.players.find(f=>f[0]===2),[2,...moving.with(5,0).with(6,0)]);
  assert.equal(await ride(friend,0),'off');
  send(friend,foot);
  send(third,moving.with(6,0));
  assert.equal(await ride(third,1),'ok');
  pilot.close(); await once(pilot,'close');
  const after=await until(third,o=>o.players?.length===2);
  assert.deepEqual(after.seats,{});
  const fresh=await join();
  assert.equal((await get(fresh)).hello,1);
  send(fresh,frame);
  const clean=await until(third,o=>o.players?.length===3);
  assert.deepEqual(clean.seats,{});
  assert.equal(clean.names[1],'同学 1');
});

test('Seat requests check distance, campus, ground and bike. Crossings, parking and disconnect release the seat', {timeout:7000},async t=>{
  const {join}=await fixture(t);
  const pilot=await join();
  await get(pilot);
  const friend=await join();
  await get(friend);
  const foot=frame.with(6,0);
  send(pilot,frame);send(friend,foot);
  await snapshot(pilot,2);
  assert.equal(await ride(friend,2),'unavailable');
  send(friend,foot.with(0,frame[0]+2.81));
  assert.equal(await ride(friend,1),'far');
  send(friend,foot.with(9,0));
  assert.equal(await ride(friend,1),'far');
  send(friend,foot.with(7,0));
  assert.equal(await ride(friend,1),'unavailable');
  send(friend,frame);
  assert.equal(await ride(friend,1),'unavailable');
  for (const stop of [frame.with(6,0),frame.with(9,0),frame.with(0,100)]) {
    send(pilot,frame);send(friend,foot);
    await until(friend,r=>r.players?.some(p=>p[0]===1&&p[7]===1&&p[10]===1&&p[1]===frame[0]));
    assert.equal(await ride(friend,1),'ok');
    await until(pilot,r=>r.seats?.[2]===1);
    send(pilot,stop);
    await until(friend,r=>r.seats&&!r.seats[2]);
  }
  send(pilot,frame);send(friend,foot);
  await until(friend,r=>r.players?.some(p=>p[0]===1&&p[1]===frame[0]));
  assert.equal(await ride(friend,1),'ok');
  friend.close(); await once(friend,'close');
  await snapshot(pilot,1);
  const next=await join();await get(next);
  send(next,foot);
  assert.equal(await ride(next,1),'ok');
});

test('Only sibling binary assets are served',async t=>{
  const dir=await mkdtemp(pathJoin(tmpdir(),'campus-check-'));
  t.after(()=>rm(dir,{recursive:true,force:true}));
  const page=pathJoin(dir,'index.html');
  await writeFile(page,'hi');
  await mkdir(pathJoin(dir,'assets-v5'));
  const bytes=randomBytes(31);
  await writeFile(pathJoin(dir,'assets-v5','rig-girl-22.bin'),bytes);
  await writeFile(pathJoin(dir,'assets-v5','.hidden.bin'),bytes);
  const {origin}=await fixture(t,{INDEX_FILE:page});
  const r=await fetch(origin+'/assets-v5/rig-girl-22.bin?v=3');
  assert.equal(r.status,200);
  assert.equal(r.headers.get('content-type'),'application/octet-stream');
  assert.match(r.headers.get('cache-control'),/immutable/);
  assert.deepEqual(Buffer.from(await r.arrayBuffer()),bytes);
  for(const name of ['.hidden.bin','a.js','empty.bin','index.html','%2findex.html.bin','/rig-girl-22.bin'])
    assert.equal((await fetch(origin+'/assets-v5/'+name)).status,404);
});

test('Private room changes are isolated, fail safely and release empty rooms', {timeout:5000},async t=>{
  const {join,health}=await fixture(t);
  const create=async()=>{
    const u=await join();
    await get(u);send(u,frame);
    return u;
  };
  const a=await create(),b=await create(),c=await create();
  await snapshot(a,3);
  send(a,{create:true});
  const first=await until(a,d=>d.hello);
  assert.match(first.room,/^[A-Z2-9]{10}$/);
  send(a,frame);
  const outsider=await until(c,d=>d.online===2);
  assert.deepEqual(Object.keys(outsider.names),['2','3']);
  assert.ok(!JSON.stringify(outsider).includes(first.room));
  send(b,{room:'INVALID'});
  assert.equal((await until(b,d=>d.roomError)).roomError,'missing');
  await snapshot(b,2);
  send(b,{room:first.room.toLowerCase()});
  assert.equal((await until(b,d=>d.hello)).room,first.room);
  send(b,frame.with(6,0));
  await snapshot(a,2);
  assert.equal(await ride(b,1),'ok');
  assert.equal((await until(c,d=>d.online===1)).players.length,1);
  send(a,{room:''});
  assert.equal((await until(a,d=>d.hello)).room,'');
  send(a,frame);
  assert.deepEqual((await until(b,d=>d.online===1)).seats,{});
  assert.equal(await ride(b,1),'unavailable');
  send(b,{room:''});
  await until(b,d=>d.hello);send(b,frame);
  await snapshot(a,3);
  send(c,{room:first.room});
  assert.equal((await until(c,d=>d.roomError)).roomError,'missing');
  assert.equal((await health()).online,3);
});

test('Dense public campus bounds the view, includes local bike pairs, and excludes distant peers', {timeout:6000},async t=>{
  const {join,health}=await fixture(t);
  const users=await Promise.all(Array.from({length:50},async()=>{
    const ws=await join();
    const {hello:id}=await get(ws);
    const same=frame.with(6,0);
    const f=id===49?frame:id===2?same.with(9,0):id===3?same.with(0,100):same;
    send(ws,f);
    return {id,ws};
  }));
  assert.equal((await health()).online,50);
  const user=id=>users.find(p=>p.id===id).ws;
  const all=await until(user(50),r=>r.campus===49&&r.players.some(p=>p[0]===49));
  assert.equal(all.online,50);
  assert.equal(all.players.length,9);
  assert.ok(!all.names[2]&&!all.names[3]);
  assert.equal(await ride(user(50),49),'ok');
  for(const id of [49,50]){
    const paired=await until(user(id),s=>s.seats?.[50]===49);
    assert.ok(paired.names[49] && paired.names[50]);
    assert.ok(paired.players.length<=9);
  }
  await snapshot(user(2),1);await snapshot(user(3),1);
});
