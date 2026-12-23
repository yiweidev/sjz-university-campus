// Local, isolated relay benchmark. Only load the static assets once so a
// simulated crowd measures the relay, independent of the browser disk cache.
import { fork } from 'node:child_process';
import { once } from 'node:events';
import { setTimeout as wait } from 'node:timers/promises';
import assert from 'node:assert/strict';
import { WebSocket } from 'ws';
import { startServer } from './server.js';

if (process.send) {
  const relay = await startServer({PORT:0, INDEX_FILE:process.env.INDEX_FILE});
  process.send({port:relay.server.address().port});
  process.once('disconnect', () => relay.close());
  let start, prev;
  process.on('message', cmd => {
    if (cmd === 'start') {
      start = performance.now();
      prev = process.cpuUsage();
      return process.send('ready');
    }
    const ms = performance.now() - start, cpu = process.cpuUsage(prev);
    process.send({
      relayPeakRSSMiB: +(process.resourceUsage().maxRSS / 1024).toFixed(1),
      relayCPUPercentOfOneCore: +((cpu.system + cpu.user) / (10 * ms)).toFixed(1)
    });
  });
} else {
  const args = process.argv.slice(2).filter(s => s !== '--tandem');
  const seconds = Number(args[0] ?? 20), players = Number(args[1] ?? 6);
  const tandem = process.argv.includes('--tandem');
  assert(Number.isInteger(seconds) && seconds >= 5 && seconds <= 600, 'Run for 5 to 600 seconds.');
  assert(Number.isInteger(players) && players >= 2 && players <= 96, 'Use 2 to 96 simultaneous handshakes.');
  const child = fork(new URL(import.meta.url), []);
  const users = Array.from({length:players}, (_,i) => ({
    name:'同行同学'+(i+1), bike:i%3===0, passenger:tandem && i%3===1,
    received:0, bytes:0, sent:0, upstream:0
  }));
  const sendFrame = (u,i,t) => {
    const radius = 12, phase = 2*Math.PI*i/players + t*(u.bike ? 1 : 0.2);
    const message = JSON.stringify([410+radius*Math.sin(phase),0.2,-1998+radius*Math.cos(phase),
      Math.atan2(Math.cos(phase),-Math.sin(phase)),u.bike?12:2.4,i%2,+u.bike,1,0,1]);
    u.ws.send(message);
    u.sent++;
    u.upstream+=Buffer.byteLength(message);
  };
  async function until(done,what) {
    const deadline = performance.now()+5000;
    while (!done()) {
      assert(performance.now()<deadline, what);
      await wait(25);
    }
  }
  let timer, measuring = false;
  try {
    const [{port}] = await once(child,'message', {signal:AbortSignal.timeout(10000)});
    const origin = 'http://127.0.0.1:' + port;
    const page = await fetch(origin);
    assert.equal(page.status,200);
    const html = await page.text();
    const assets = [...new Set(html.match(/assets-v5\/[a-z0-9.-]+\.bin/g))];
    assert.ok(assets.length,'Build index.html with assets-v5 before running this test.');
    let assetBytes = 0;
    for (const asset of assets) {
      const response = await fetch(origin+'/'+asset);
      assert.equal(response.status,200,asset);
      const bytes = (await response.arrayBuffer()).byteLength;
      assert.equal(bytes,Number(response.headers.get('content-length')));
      assert.ok(bytes>0);
      assetBytes+=bytes;
    }
    await Promise.all(users.map(async u => {
      const ws = u.ws = new WebSocket('ws://127.0.0.1:' + port + '/ws', {origin});
      await once(ws,'open');
      ws.send(JSON.stringify({join:'public',name:u.name,compact:1}));
      const hello = JSON.parse((await once(ws,'message',{signal:AbortSignal.timeout(5000)}))[0]);
      assert.equal(hello.room,'');
      u.id = hello.hello;
      assert.ok(Number.isSafeInteger(u.id) && u.id > 0);
      ws.on('message', (b,binary) => {
        if (measuring) u.bytes+=b.length;
        if (!binary) {
          const msg = JSON.parse(b);
          if (msg.names) u.meta=msg;
          if (msg.rideResult) assert.equal(msg.rideResult,'ok');
          return;
        }
        if (!measuring) return;
        assert.equal(u.meta.online,players);
        assert.equal(u.meta.campus,players);
        assert.equal(u.meta.names[u.id],u.name);
        assert.equal(b.length%20,0);
        assert.ok(b.length<=9*20 && b.length>=Math.min(8,players)*20);
        const view = new Map();
        for(let offset=0;offset<b.length;offset+=20) {
          view.set(b.readUInt32LE(offset),b.subarray(offset+4,offset+18));
        }
        assert.ok(view.has(u.id));
        if (u.passenger) assert.equal(u.meta.seats[u.id],u.driver);
        for (const [guest,driver] of Object.entries(u.meta.seats)) {
          assert.ok(view.has(+guest) && view.has(driver));
          assert.deepEqual(view.get(+guest),view.get(driver));
        }
        u.received++;
      });
    }));
    users.forEach((u,i)=>sendFrame(u,u.passenger?i-1:i,0));
    await until(()=>users.every(u=>u.meta?.campus===players),'Incomplete campus');
    const guests = users.filter(u=>u.passenger);
    users.forEach((u,i)=>{
      if (!u.passenger) return;
      u.driver=users[i-1].id;
      u.ws.send(JSON.stringify({ride:u.driver}));
    });
    await until(()=>guests.every(u=>u.meta.seats[u.id]===u.driver),'Missing rear seats');
    child.send('start');
    await once(child,'message');
    for (const u of users) u.sent=u.upstream=0;
    const started = performance.now();
    measuring = true;
    timer = setInterval(()=>{
      const t=(performance.now()-started)/1000;
      users.forEach((u,i)=>sendFrame(u,i,t));
    },50);
    await wait(seconds*1000);
    clearInterval(timer);
    measuring = false;
    const duration = (performance.now()-started)/1000;
    child.send('report');
    const [metrics] = await once(child,'message');
    const snapshots = users.map(u=>u.received);
    assert.ok(users.every(u=>u.ws.readyState===WebSocket.OPEN && u.received>=10*duration));
    const kbps = field => +(users.reduce((sum,u)=>sum+u[field],0)*8/1000/duration).toFixed(1);
    console.log(JSON.stringify({
      seconds,players,occupiedRearSeats:guests.length,htmlBytes:Buffer.byteLength(html),assetBytes,
      clientUpdates:users.reduce((sum,u)=>sum+u.sent,0),
      snapshotsPerClient:[Math.min(...snapshots),Math.max(...snapshots)],
      relayInboundPayloadKbps:kbps('upstream'),relayOutboundPayloadKbps:kbps('bytes'),...metrics
    },null,2));
  } finally {
    clearInterval(timer);
    for (const u of users) u.ws?.terminate();
    if (child.connected) child.disconnect();
  }
}
