import { createServer } from 'node:http';
import { createReadStream } from 'node:fs';
import { stat } from 'node:fs/promises';
import { pipeline } from 'node:stream';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { timingSafeEqual } from 'node:crypto';
import { WebSocket, WebSocketServer } from 'ws';

const capacity = 5;
const localCode = 'campus-local';
const defaultPage = fileURLToPath(new URL('../index.html', import.meta.url));
const flag = n => n === 0 || n === 1;
const isLocal = host => ['127.0.0.1', 'localhost', '::1', '[::1]'].includes(host);

// Compare fixed-width UTF-8 values, including their exact byte lengths.
function credential(s) {
  const buf = Buffer.alloc(258);
  buf.writeUInt16LE(Buffer.byteLength(s));
  buf.write(s, 2);
  return buf;
}

function validFrame(v) {
  if (!Array.isArray(v) || v.length !== 10 || !v.every(Number.isFinite)) return false;
  const [x, y, z, yaw, speed, avatar, bike, ground, steer, site] = v;
  return Math.abs(x) <= 5000 && y >= -100 && y <= 200 && Math.abs(z) <= 5000 &&
    Math.abs(yaw) <= 3.15 && Math.abs(speed) <= 20 && Math.abs(steer) <= 1 &&
    [avatar, bike, ground, site].every(flag);
}

function displayName(value, id) {
  const raw = typeof value === 'string' ? value : '';
  const clean = raw.normalize('NFKC').replace(/[^\p{L}\p{N} _·.\-]/gu, '')
    .replace(/ +/g, ' ').trim();
  return [...clean].slice(0, 12).join('').trim() || '同学 ' + id;
}

// Link sockets rather than slot numbers: a new visitor must not inherit the
// seat of someone who just left. At most one pair can contain a given socket.
function release(ws) {
  if (ws.passenger) ws.passenger.driver = null;
  if (ws.driver) ws.driver.passenger = null;
  ws.driver = ws.passenger = null;
}

function distance(a, b) {
  return Math.hypot(a[1] - b[1], a[2] - b[2], a[3] - b[3]);
}

function board(ws, driver) {
  if (!ws.frame || !driver?.frame || driver.readyState !== WebSocket.OPEN ||
      ws === driver || ws.frame[7] || !driver.frame[7] || ws.driver || ws.passenger ||
      driver.driver || !ws.frame[8] || !driver.frame[8]) return 'unavailable';
  if (driver.passenger) return 'full';
  if (ws.frame[10] !== driver.frame[10] || distance(ws.frame, driver.frame) > 2.8) return 'far';
  ws.driver = driver;
  driver.passenger = ws;
  return 'ok';
}

export async function startServer(env = process.env) {
  const host = env.HOST || '127.0.0.1';
  const port = Number(env.PORT ?? 8787);
  const page = env.INDEX_FILE || defaultPage;
  const origin = env.PUBLIC_ORIGIN || '';
  const local = isLocal(host) && !origin;
  const code = env.JOIN_CODE || (local ? localCode : '');
  if (!local) {
    let u;
    try { u = new URL(origin); } catch {}
    if (!u || u.protocol !== 'https:' || u.origin !== origin) {
      throw Error('Set PUBLIC_ORIGIN to the exact public HTTPS origin, without a path or trailing slash.');
    }
  }
  if (code.length < 8 || code.length > 64 || code !== code.trim() || (!local && code === localCode))
    throw Error('Set a private JOIN_CODE of 8 to 64 characters.');
  if (!(await stat(page)).isFile()) throw Error('INDEX_FILE must be the built campus HTML file.');
  const expected = credential(code);
  const players = new Map();
  const sockets = new WebSocketServer({
    noServer: true, perMessageDeflate: false, maxPayload: 512
  });
  let downloads = 0;
  const server = createServer({ headersTimeout: 10000, requestTimeout: 15000 }, async (req, res) => {
    res.setHeader('X-Content-Type-Options', 'nosniff');
    res.setHeader('Referrer-Policy', 'no-referrer');
    res.setHeader('Cache-Control', 'no-store');
    const end = status => res.writeHead(status).end();
    if (req.method !== 'GET' && req.method !== 'HEAD') return end(405);
    const path = req.url.split('?')[0];
    if (path === '/healthz') {
      res.writeHead(200, { 'Content-Type':'application/json' });
      return res.end(JSON.stringify({ ok:true, capacity, online: players.size }));
    }
    if (path !== '/' && path !== '/index.html') return end(404);
    // Stream one fixed file. No filesystem path ever comes from the request.
    try {
      const file = await stat(page);
      if (res.destroyed) return;
      const tag = 'W/"' + file.size + '-' + Math.floor(file.mtimeMs) + '"';
      res.setHeader('ETag', tag);
      res.setHeader('Cache-Control', 'no-cache');
      if (req.headers['if-none-match'] === tag) return end(304);
      if (downloads >= 10) return end(503);
      res.writeHead(200, { 'Content-Type':'text/html; charset=utf-8', 'Content-Length':file.size });
      if (req.method === 'HEAD') return res.end();
      downloads++;
      pipeline(createReadStream(page), res, () => { downloads--; });
    } catch { end(503); }
  });
  server.maxConnections = 64;
  server.setTimeout(30000);

  // A small global allowance applies only to new handshakes, never to movement.
  let tokens = 24, last = performance.now();
  server.on('upgrade', (req, socket, head) => {
    const reject = status => socket.end('HTTP/1.1 ' + status + '\r\nConnection: close\r\nContent-Length: 0\r\n\r\n');
    if (req.url !== '/ws') return reject('404 Not Found');
    if (local) {
      const h = req.headers.host || '';
      const localHosts = ['127.0.0.1', 'localhost', '[::1]'];
      const suffix = server.address().port === 80 ? '' : ':' + server.address().port;
      if (!localHosts.some(x => h === x + suffix) || req.headers.origin !== 'http://' + h)
        return reject('403 Forbidden');
    } else if (req.headers.origin !== origin || req.headers.host !== new URL(origin).host) {
      return reject('403 Forbidden');
    }
    const now = performance.now();
    tokens = Math.min(24, tokens + (now - last) / 2000);
    last = now;
    if (tokens < 1 || sockets.clients.size >= 12) return reject('429 Too Many Requests');
    tokens--;
    sockets.handleUpgrade(req, socket, head, ws => sockets.emit('connection', ws, req));
  });

  sockets.on('connection', ws => {
    // Return the slot before sending a server-initiated close. A reconnect
    // can reach us before the old socket completes its closing handshake.
    const vacate = () => {
      clearTimeout(expiry);
      release(ws);
      if (id && players.get(id) === ws) players.delete(id);
    };
    const close = (n, msg) => {
      vacate();
      ws.close(n, msg);
      setTimeout(() => { if (ws.readyState !== WebSocket.CLOSED) ws.terminate(); }, 1500).unref();
    };
    let id = 0, budget = 32, prev = performance.now();
    const expiry = setTimeout(() => close(4001, 'Join timeout'), 5000);
    ws.alive = true;
    ws.on('pong', () => { ws.alive = true; });
    ws.on('error', () => ws.terminate());
    ws.on('close', vacate);
    ws.on('message', (raw, binary) => {
      if (ws.readyState !== WebSocket.OPEN) return;
      const now = performance.now();
      budget = Math.min(32, budget + 30 * (now - prev) / 1000);
      prev = now;
      if (binary || budget < 1) return close(4003, 'Invalid packet or rate');
      budget--;
      let v;
      try { v = JSON.parse(raw.toString()); }
      catch { return close(4003, 'Invalid JSON'); }
      if (!id) {
        if (typeof v?.join !== 'string' || v.join.length > 64 || !timingSafeEqual(expected, credential(v.join)))
          return close(4001, 'Join denied');
        if (players.size >= capacity) return close(4002, 'Room full');
        clearTimeout(expiry);
        id = 1;
        while (players.has(id)) id++;
        ws.nickname = displayName(v.name, id);
        players.set(id, ws);
        ws.send(JSON.stringify({ hello: id }));
        return;
      }
      if (Number.isInteger(v?.ride) && v.ride >= 0 && v.ride <= capacity) {
        if (v.ride === 0) release(ws);
        const result = v.ride === 0 ? 'off' : board(ws, players.get(v.ride));
        ws.send(JSON.stringify({ rideResult: result }));
        return;
      }
      if (!validFrame(v)) return close(4003, 'Invalid frame');
      const nextFrame = [id, ...v];
      // Keep a normal outfit change or the small vertical motion of a curb.
      // Release both sides before a bike disappears, a rider changes campuses
      // or the driver teleports. Regular transforms are sourced from the bike.
      if ((ws.passenger && (!nextFrame[7] || distance(nextFrame, ws.frame) > 12)) ||
          (ws.driver && nextFrame[7]) || (ws.frame && ws.frame[10] !== nextFrame[10])) release(ws);
      ws.frame = nextFrame;
    });
  });

  await new Promise((resolve, reject) => {
    server.once('error', reject);
    server.listen(port, host, () => {
      server.off('error', reject);
      resolve();
    });
  });
  const heartbeat = setInterval(() => {
    for (const ws of sockets.clients) {
      if (!ws.alive) ws.terminate();
      else if (ws.readyState === WebSocket.OPEN) { ws.alive = false; ws.ping(); }
    }
  }, 15000);
  // Schedule against a monotonic clock so timer rounding does not slow the room
  // down on hosts with coarse timers. Skip missed ticks instead of bursting.
  const period = 1000 / 12;
  let next = performance.now() + period;
  let tick = setTimeout(broadcast, period);
  function broadcast() {
    const now = performance.now();
    next += period;
    if (next < now + period / 2) next = now + period;
    tick = setTimeout(broadcast, next - now);
    if (!players.size) return;
    const frames = [], names = {}, seats = {};
    for (const [id, ws] of players) {
      if (!ws.frame || ws.readyState !== WebSocket.OPEN) continue;
      names[id] = ws.nickname;
      if (ws.driver?.readyState === WebSocket.OPEN) {
        const [bikeId,x,y,z,a,speed,,,grounded,steer,site] = ws.driver.frame;
        seats[id] = bikeId;
        frames.push([id,x,y,z,a,speed,ws.frame[6],0,grounded,steer,site]);
      } else frames.push(ws.frame);
    }
    const snapshot = JSON.stringify({ players: frames, names, seats });
    for (const ws of players.values())
      if (ws.readyState === WebSocket.OPEN && ws.bufferedAmount < 8192) ws.send(snapshot);
  }
  const close = () => {
    clearTimeout(tick);
    clearInterval(heartbeat);
    for (const ws of sockets.clients) ws.terminate();
    sockets.close();
    return new Promise(resolve => {
      server.close(resolve);
      server.closeAllConnections();
    });
  };
  return { server, close };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const room = await startServer();
  console.log('Campus room listening on port', room.server.address().port, '(5 seats)');
  for (const signal of ['SIGINT', 'SIGTERM']) process.once(signal, () => room.close());
}
