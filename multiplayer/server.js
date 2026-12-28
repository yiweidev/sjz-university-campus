import { createServer } from 'node:http';
import { createReadStream } from 'node:fs';
import { stat } from 'node:fs/promises';
import { pipeline } from 'node:stream';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { randomBytes } from 'node:crypto';
import { dirname, join } from 'node:path';
import { WebSocket, WebSocketServer } from 'ws';

const defaultPage = fileURLToPath(new URL('../index.html', import.meta.url));
const flag = n => n === 0 || n === 1;
const isLocal = host => ['127.0.0.1', 'localhost', '::1', '[::1]'].includes(host);

const roomAlphabet = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
function invite() {
  return Array.from(randomBytes(10),byte=>roomAlphabet[byte%32]).join('');
}
function newRoom(code) {
  return {code,players:new Map(),available:new Set(),highId:0,planes:[],pots:[],serial:0};
}

// Only completed actions travel over the wire. The room never holds images,
// meshes or flight state. A receipt belongs to a connection, not a slot number.
function sendEvent(ws,body){
  if(!ws?.events||ws.readyState!==WebSocket.OPEN||ws.bufferedAmount>=8192)return false;
  ws.send(body);
  return true;
}
const wire=(type,...data)=>JSON.stringify([type,...data]);
function announce(room,type,...data){
  const body=wire(type,...data);
  for(const peer of room.players.values())sendEvent(peer,body);
}
function replay(room,ws){
  for(const row of room.planes)sendEvent(ws,wire('land',...row));
  for(const row of room.pots)sendEvent(ws,wire('clay',...row));
  if(room.best)sendEvent(ws,wire('best',...room.best));
  if(room.relay)sendEvent(ws,wire('record',...room.relay));
}
function action(room,ws,id,v,now){
  if(!ws.frame)return;
  const f=ws.driver?.frame||ws.frame;
  const [type,...args]=v;
  const reply=(key,...data)=>sendEvent(ws,wire(key,...data));
  if(type==='gift'&&args.length===1){
    const target=room.players.get(args[0]),at=target?.driver?.frame||target?.frame;
    if(!at||target===ws||f[10]!==at[10]||distance(f,at)>4||
        !sendEvent(target,wire('gift',ws.nickname)))return reply('refused');
    return reply('given',args[0]);
  }
  if(type==='clay'&&args.length===4&&args.every(i=>Number.isInteger(i)&&i>=0&&i<=255)&&args[3]<=2){
    const exhibit=[...args,ws.nickname];
    if(room.pots.length===4)room.pots.shift();
    room.pots.push(exhibit);
    const data=wire('clay',...exhibit);
    for(const peer of room.players.values())if(peer!==ws)sendEvent(peer,data);
    return;
  }
  if(type==='take'){
    const key=Number.isSafeInteger(args[0])?args[0]:0;
    const j=room.planes.findIndex(p=>p[0]===key),p=room.planes[j];
    if(!p||ws.ticket||p[1]===id||p[2]!==f[10]||
       Math.hypot(f[1]-p[3],f[2]-p[4],f[3]-p[5])>4)return reply('lost',key);
    ws.ticket=room.planes.splice(j,1)[0];
    return announce(room,'take',key,id);
  }
  if(type==='land'&&args.length===8){
    const [site,x,y,z,dist,paper,note,ref]=args;
    const prev=ws.ticket;
    if(![x,y,z,dist].every(Number.isFinite)||!flag(site)||site!==f[10]||
       Math.abs(x)>1800||Math.abs(z)>3100||y< -5||y>100||dist<0||dist>500||
       ![0,1,2].includes(paper)||typeof note!=='string'||[...note].length>15||
       !Number.isSafeInteger(ref)||(ref&&ref!==prev?.[0]))return reply('lost',Number.isSafeInteger(ref)?ref:0);
    const r=n=>Math.round(n*100)/100;
    const total=r((ref?prev[6]:0)+dist),legs=ref?prev[9]+1:1;
    const msg=ref?prev[8]:note.replace(/[\p{C}<>]/gu,'').trim();
    const plane=[++room.serial,id,site,r(x),r(y),r(z),total,ref?prev[7]:paper,msg,legs];
    if(ref)ws.ticket=null;
    if(room.planes.length===12)room.planes.shift();
    room.planes.push(plane);
    announce(room,'land',...plane);
    if(ref&&(!room.relay||total>room.relay[0])){
      room.relay=[total,legs,ws.nickname];
      announce(room,'record',...room.relay);
    }
    return;
  }
  // A casual split timer. The client determines the objective, the server
  // checks sequence, site, approximate position and elapsed monotonic time.
  if(type==='split'&&args.length===1&&f[10]===0){
    const i=args[0];
    const inside=(x,z,r)=>Math.hypot(f[1]-x,f[3]-z)<r;
    if(i===0&&inside(201,-223,34)){ws.race=[now,1];return}
    if(!ws.race||ws.race[1]!==i)return;
    // Shangde lectern south of the library, in the same world frame as places11.js.
    if((i===1&&inside(-162,-205,55)&&f[2]>8)||(i===2&&inside(-109.553,-138.72,24))){
      ws.race[1]++;return;
    }
    if(i===3&&inside(-6.4,498,9)){
      const ms=Math.round(now-ws.race[0]);ws.race=null;
      if(ms>0&&(!room.best||ms<room.best[0])){
        room.best=[ms,ws.nickname];announce(room,'best',...room.best);
      }
    }
  }
}

function validFrame(v) {
  if (!Array.isArray(v) || v.length !== 10 || !v.every(Number.isFinite)) return false;
  const [x, y, z, yaw, speed, avatar, bike, ground, steer, site] = v;
  return Math.abs(x) <= 5000 && y >= -100 && y <= 200 && Math.abs(z) <= 5000 &&
    Math.abs(yaw) <= 3.15 && Math.abs(speed) <= 30 && Math.abs(steer) <= 1 &&
    [avatar, ground, site].every(flag) && (flag(bike)||bike===2);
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

// Riders and passengers are indexed as one group; pruning can never split a bike.
// A coarse grid bounds each query to 7 x 7 cells. A 3 m grid keeps close bikes
// in the candidate set even if hundreds of players gather at the same landmark.
const slotsInView = 9; // yourself plus eight visible peers
const rangeSquared = 72 * 72;
const key = (x,z) => x * 4096 + z; // world bounds ±5000, minimum tile size 3
function index(grid,size,ws) {
  const f = ws.frame;
  const k = key(Math.floor(f[1]/size),Math.floor(f[3]/size));
  let bucket = grid.get(k);
  if (!bucket) grid.set(k,bucket=[]);
  if (f[7] && !ws.passenger && f[8] && !bucket.bike) bucket.bike = ws;
  bucket.push(ws);
}
function neighborhood(center, {near,wide}) {
  const [id,x,y,z] = center.frame;
  const best = [], seen = new Set([center]);
  function offer(peer) {
    if (seen.has(peer)) return;
    seen.add(peer);
    const f = peer.frame;
    const d = (x-f[1])**2 + (y-f[2])**2 + (z-f[3])**2;
    if (d > rangeSquared) return;
    const boardable = !center.frame[7] && f[7] && f[8] && !peer.passenger && d <= 2.8**2;
    const rank = boardable ? d-10 : d;
    let i = best.length;
    while (i && rank < best[i-1].rank) i--;
    if (i < slotsInView-1) {
      best.splice(i,0,{rank,peer});
      if (best.length>=slotsInView) best.pop();
    }
  }
  function query(grid,size,r) {
    const a = Math.floor(x/size), b = Math.floor(z/size);
    for (let i=a-r;i<=a+r;i++) for(let j=b-r;j<=b+r;j++) {
      const group = grid.get(key(i,j));
      if (!group) continue;
      if (group.bike) offer(group.bike);
      // Bound crowded-cell work independent of the population. Different
      // observers see different samples, stable while the cell is unchanged.
      const count = Math.min(24,group.length);
      const first = group.length>count ? (id*13)%group.length : 0;
      for (let n=0;n<count;n++) offer(group[(first+n)%group.length]);
    }
  }
  query(near,3,1);
  query(wide,24,3);
  const local = [center];
  if (center.passenger) local.push(center.passenger);
  for (const {peer} of best) {
    if (local.length + (peer.passenger?2:1) > slotsInView) continue;
    local.push(peer);
    if (peer.passenger) local.push(peer.passenger);
  }
  return local;
}

function ridingFrame(ws) {
  if (!ws.driver) return ws.frame;
  const [,x,y,z,a,speed,,,grounded,steer,site] = ws.driver.frame;
  return [ws.frame[0],x,y,z,a,speed,ws.frame[6],0,grounded,steer,site];
}

// Compact v2: 20 bytes per transform. Coordinates in mm (height in cm).
function pack(frame) {
  const [id,x,y,z,a,speed,style,bike,grounded,steer,site] = frame;
  const out = Buffer.allocUnsafeSlow(20);
  out.writeUInt32LE(id,0);
  out.writeInt32LE(Math.round(x*1000),4);
  out.writeInt32LE(Math.round(z*1000),8);
  out.writeInt16LE(Math.round(y*100),12);
  out.writeInt16LE(Math.round(a*10000),14);
  out.writeInt16LE(Math.round(speed*1000),16);
  out.writeInt8(Math.round(steer*100),18);
  out[19] = style | Number(!!bike)<<1 | grounded<<2 | site<<3 | Number(bike===2)<<4;
  return out;
}

function broadcastPlayers(players,now) {
  const campuses = [0,1].map(() => ({near:new Map(),wide:new Map(),count:0}));
  const groups = [];
  for (const ws of players.values()) {
    if (!ws.frame || ws.readyState !== WebSocket.OPEN) continue;
    ws.visibleFrame = ridingFrame(ws);
    ws.packet = pack(ws.visibleFrame);
    const campus = campuses[ws.visibleFrame[10]];
    campus.count++;
    if (!ws.driver) {
      groups.push(ws);
      index(campus.near,3,ws);
      index(campus.wide,24,ws);
    }
  }
  for (const center of groups) {
    const campus = campuses[center.frame[10]];
    const view = neighborhood(center,campus);
    const names = {}, seats = {};
    for (const ws of view) {
      names[ws.frame[0]] = ws.nickname;
      if (ws.driver) seats[ws.frame[0]] = ws.driver.frame[0];
    }
    const meta = {online:players.size,campus:campus.count,names,seats};
    const recipients = center.passenger ? [center,center.passenger] : [center];
    for (const ws of recipients) {
      if (ws.bufferedAmount >= 8192 || ws.readyState !== WebSocket.OPEN) continue;
      if (!ws.compact) {
        ws.send(JSON.stringify({...meta,players:view.map(p=>p.visibleFrame)}));
        continue;
      }
      const info = JSON.stringify(meta);
      const packet = Buffer.concat(view.map(p=>p.packet));
      const changed = info !== ws.lastMeta;
      if (!changed && ws.lastPacket?.equals(packet) && now-ws.lastSend<1000) continue;
      if (changed) {
        ws.send(info);
        ws.lastMeta = info;
      }
      ws.send(packet);
      ws.lastPacket = packet;
      ws.lastSend = now;
    }
  }
}

export async function startServer(env = process.env) {
  const host = env.HOST || '127.0.0.1';
  const port = Number(env.PORT ?? 8787);
  const page = env.INDEX_FILE || defaultPage;
  const origin = env.PUBLIC_ORIGIN || '';
  const local = isLocal(host) && !origin;
  if (!local) {
    let u;
    try { u = new URL(origin); } catch {}
    if (!u || u.protocol !== 'https:' || u.origin !== origin) {
      throw Error('Set PUBLIC_ORIGIN to the exact public HTTPS origin, without a path or trailing slash.');
    }
  }
  if (!(await stat(page)).isFile()) throw Error('INDEX_FILE must be the built campus HTML file.');
  const lobby = newRoom('');
  const rooms = new Map([['',lobby]]);
  let online = 0;
  const sockets = new WebSocketServer({
    noServer: true, perMessageDeflate: false, maxPayload: 512
  });
  const server = createServer({ headersTimeout: 10000, requestTimeout: 15000 }, async (req, res) => {
    res.setHeader('X-Content-Type-Options', 'nosniff');
    res.setHeader('Referrer-Policy', 'no-referrer');
    res.setHeader('Cache-Control', 'no-store');
    const end = status => res.writeHead(status).end();
    if (req.method !== 'GET' && req.method !== 'HEAD') return end(405);
    const path = req.url.split('?')[0];
    if (path === '/healthz') {
      res.writeHead(200, { 'Content-Type':'application/json' });
      return res.end(JSON.stringify({ ok:true, capacity:null, online, protocol:2 }));
    }
    const asset = /^\/assets-v5\/([a-z0-9][a-z0-9.-]*\.bin)$/.exec(path);
    if (path !== '/' && path !== '/index.html' && !asset) return end(404);
    const filePath = asset ? join(dirname(page),'assets-v5',asset[1]) : page;
    try {
      const file = await stat(filePath);
      if (res.destroyed) return;
      const tag = 'W/"' + file.size + '-' + Math.floor(file.mtimeMs) + '"';
      res.setHeader('ETag', tag);
      res.setHeader('Cache-Control', asset?'public, max-age=31536000, immutable':'no-cache');
      if (req.headers['if-none-match'] === tag) return end(304);
      res.writeHead(200, { 'Content-Type':asset?'application/octet-stream':'text/html; charset=utf-8', 'Content-Length':file.size });
      if (req.method === 'HEAD') return res.end();
      pipeline(createReadStream(filePath), res, () => {});
    } catch (e) { end(e.code==='ENOENT'?404:503); }
  });
  server.setTimeout(30000);

  // A small global allowance applies only to new handshakes, never to movement.
  let tokens = 96, last = performance.now();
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
    tokens = Math.min(96, tokens + (now - last) / 125);
    last = now;
    if (tokens < 1) return reject('429 Too Many Requests');
    tokens--;
    sockets.handleUpgrade(req, socket, head, ws => sockets.emit('connection', ws, req));
  });

  sockets.on('connection', ws => {
    // Return the slot before sending a server-initiated close. A reconnect
    // can reach us before the old socket completes its closing handshake.
    const vacate = () => {
      clearTimeout(expiry);
      release(ws);
      if (id && room.players.get(id) === ws) {
        room.players.delete(id);
        for(const plane of room.planes)if(plane[1]===id)plane[1]=0;
        ws.ticket=ws.race=null;
        room.available.add(id);
        while (room.highId && room.available.delete(room.highId)) room.highId--;
        if (!room.players.size && room.code) rooms.delete(room.code);
        id = 0;
        online--;
      }
    };
    const enter = dest => {
      if (dest!==room) {
        vacate();
        room = dest;
        id = room.available.size ? room.available.keys().next().value : ++room.highId;
        room.available.delete(id);
        room.players.set(id,ws);
        online++;
        ws.frame = ws.lastMeta = ws.lastPacket = null;
        ws.nickname = displayName(ws.name,id);
      }
      ws.send(JSON.stringify({hello:id,room:room.code}));
      if(ws.events)replay(room,ws);
    };
    const close = (n, msg) => {
      vacate();
      ws.close(n, msg);
      setTimeout(() => { if (ws.readyState !== WebSocket.CLOSED) ws.terminate(); }, 1500).unref();
    };
    let room, id = 0, actions = 8, budget = 32, changes = 8, prev = performance.now();
    const expiry = setTimeout(() => close(4001, 'Join timeout'), 5000);
    ws.alive = true;
    ws.on('pong', () => { ws.alive = true; });
    ws.on('error', () => ws.terminate());
    ws.on('close', vacate);
    ws.on('message', (raw, binary) => {
      if (ws.readyState !== WebSocket.OPEN) return;
      const now = performance.now();
      actions = Math.min(8,actions+(now-prev)/400);
      changes = Math.min(8,changes+(now-prev)/1000);
      budget = Math.min(32, budget + 30 * (now - prev) / 1000);
      prev = now;
      if (binary || budget < 1) return close(4003, 'Invalid packet or rate');
      budget--;
      let v;
      try { v = JSON.parse(raw.toString()); }
      catch { return close(4003, 'Invalid JSON'); }
      if (!id) {
        if (v?.join!=='public') return close(4001,'Use the new public lobby');
        ws.compact = v.compact===1;ws.events=v.actions===9;
        ws.name = v.name;
        return enter(lobby);
      }
      if (v?.create===true || typeof v?.room==='string') {
        if (changes<1) return ws.send(JSON.stringify({roomError:'later'}));
        changes--;
        if (v.create===true) {
          let token;
          do { token = invite(); } while (rooms.has(token));
          const newGroup = newRoom(token);
          rooms.set(token,newGroup);
          return enter(newGroup);
        }
        const dest = rooms.get(v.room.trim().toUpperCase());
        if (!dest) return ws.send(JSON.stringify({roomError:'missing'}));
        return enter(dest);
      }
      if (Number.isSafeInteger(v?.ride) && v.ride >= 0) {
        if (v.ride === 0) release(ws);
        const result = v.ride === 0 ? 'off' : board(ws, room.players.get(v.ride));
        ws.send(JSON.stringify({ rideResult: result }));
        return;
      }
      if(ws.events&&Array.isArray(v)&&typeof v[0]==='string'){
        if(actions<1)return;
        actions--;action(room,ws,id,v,now);return;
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
    for (const {players} of rooms.values()) if (players.size) broadcastPlayers(players,now);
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
  console.log('Campus room listening on port', room.server.address().port, '(proximity updates)');
  for (const signal of ['SIGINT', 'SIGTERM']) process.once(signal, () => room.close());
}
