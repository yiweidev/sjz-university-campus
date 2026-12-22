// Measure the relay in a separate process from five local socket clients.
// No upstream host, account or running campus instance is used.
import { fork } from 'node:child_process';
import { once } from 'node:events';
import { randomBytes } from 'node:crypto';
import { setTimeout as wait } from 'node:timers/promises';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';
import { WebSocket } from 'ws';
import { startServer } from './server.js';

if (process.send) {
  const relay = await startServer({ PORT:0, JOIN_CODE:process.env.JOIN_CODE, INDEX_FILE:process.env.INDEX_FILE });
  const start = performance.now(), prev = process.cpuUsage();
  process.send({ port:relay.server.address().port });
  process.once('disconnect', () => relay.close());
  process.once('message', () => {
    const ms = performance.now() - start, cpu = process.cpuUsage(prev);
    process.send({
      relayPeakRSSMiB: +(process.resourceUsage().maxRSS / 1024).toFixed(1),
      relayCPUPercentOfOneCore: +((cpu.system + cpu.user) / (10 * ms)).toFixed(1)
    });
  });
} else {
  const seconds = Number(process.argv[2] || 20);
  assert(Number.isInteger(seconds) && seconds >= 5 && seconds <= 600, 'Run for 5 to 600 seconds.');
  const code = randomBytes(16).toString('hex');
  const child = fork(new URL(import.meta.url), [], { env: { ...process.env, JOIN_CODE:code } });
  const users = Array.from({length:5}, (_,i) => ({ received:0, bytes:0, sent:0, name:'同行同学'+(i+1) }));
  const tandem = process.argv.includes('--tandem');
  let send;
  try {
    const [{port}] = await once(child,'message');
    const origin = 'http://127.0.0.1:' + port;
    const copies = await Promise.all(users.map(async () => {
      const res = await fetch(origin);
      assert.equal(res.status,200);
      let n=0;
      const hash = createHash('sha256');
      for await (const buf of res.body) { n+=buf.length; hash.update(buf); }
      assert.equal(n,Number(res.headers.get('content-length')));
      return { bytes:n, digest:hash.digest('hex') };
    }));
    assert.ok(copies.every(c => c.digest === copies[0].digest));
    await Promise.all(users.map(async u => {
      const ws = u.ws = new WebSocket('ws://127.0.0.1:' + port + '/ws', { origin });
      await once(ws,'open');
      ws.send(JSON.stringify({join:code,name:u.name}));
      u.id = JSON.parse((await once(ws,'message'))[0].toString()).hello;
      ws.on('message', b => {
        const { players, seats, names } = JSON.parse(b.toString());
        if (!players || players.length !== 5) return;
        assert.equal(names[u.id],u.name);
        if (tandem && (seats[2]!==1 || seats[4]!==3)) return;
        if (tandem) {
          for (const seat of [2,4]) {
            const driver=players.find(p=>p[0]===seat-1), guest=players.find(p=>p[0]===seat);
            assert.deepEqual(driver.slice(1,6), guest.slice(1,6));
          }
        }
        u.received++;
        u.bytes += b.length;
      });
    }));
    if (tandem) {
      for (const u of users) u.ws.send(JSON.stringify([410+u.id,0,-1998,0,0,u.id%2,u.id%2,1,0,1]));
      await wait(150);
      for (const u of users) if (u.id%2===0) u.ws.send(JSON.stringify({ride:u.id-1}));
      await wait(150);
      assert.ok(users.every(u=>u.received), 'Seats were not established');
      for (const u of users) u.received=u.bytes=0;
    }
    const started = performance.now();
    send = setInterval(() => {
      for (const u of users) {
        const x=(performance.now()-started)/1000 + u.id;
        const bike=tandem?u.id%2:1;
        const radius=tandem?6:14;
        u.ws.send(JSON.stringify([410 + radius*Math.sin(x), 0.2, -1998 + radius*Math.cos(x),
          Math.atan2(Math.sin(x), Math.cos(x)), 6.145, u.id%2, bike, 1, Math.sin(x), 1]));
        u.sent++;
      }
    }, 50);
    await wait(seconds * 1000);
    clearInterval(send);
    const duration = (performance.now() - started) / 1000;
    child.send('report');
    const [metrics] = await once(child,'message');
    const snapshots = users.map(u => u.received);
    assert.ok(users.every(u => u.ws.readyState===WebSocket.OPEN && u.received>=10*duration));
    console.log(JSON.stringify({
      seconds, players:users.length, occupiedRearSeats:tandem?2:0, htmlBytesPerClient:copies[0].bytes,
      clientUpdates:users.reduce((sum,u)=>sum+u.sent,0), fullSnapshotsPerClient:snapshots,
      relayOutboundPayloadKbps:+(users.reduce((sum,u)=>sum+u.bytes,0)*8/1000/duration).toFixed(1),
      ...metrics
    }, null, 2));
  } finally {
    clearInterval(send);
    for (const u of users) u.ws?.terminate();
    if (child.connected) child.disconnect();
  }
}
