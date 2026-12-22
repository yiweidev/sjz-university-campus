# 石院漫游 · 五人同行

一台服务器开一个房间，最多 **5 人**。每位玩家用自己的浏览器渲染校园，可以选择不同角色、切换视角、骑车带人和跨校区移动。服务器每秒约 12 次广播位置与动作。游客看网页不占房间名额，输入口令加入后才占一个位置。打卡进度仍由各自浏览器保存。

本服务面向熟人小组，信任客户端提供的坐标。房间没有账号、聊天、存档同步或服务器碰撞裁决。这里的联机仅适用于网页端，UE5 Windows 版独立运行。GitHub Pages 上的静态站点可以单人游览，联机请打开自行部署的域名。

## 先用本机试跑

把 `multiplayer/` 与已生成的 `index.html` 放在同一目录。安装 Node.js 22 或 24 和 npm。在 `multiplayer/` 中运行以下命令。

```sh
npm ci --ignore-scripts
npm test
npm start
```

在本机浏览器打开 [http://127.0.0.1:8787](http://127.0.0.1:8787)，输入昵称、选择角色，再进入校园。点击右上角「角色 · 联机」，输入本地演示口令 `campus-local` 并点击「加入」。再开另一个浏览器窗口，选择另一位角色，以同样方式加入。看到「同行 2/5」后去同一校区，在出生点附近走几步，确认能互相看见。按 1 回到校门，按 N 换校区。退出探索模式会离开房间。

### 两人骑同一辆车

1. 先在同一校区碰面。一人落地后按 B 召唤自行车，停下来等同伴。
2. 另一人步行到距离车主 2.8 米内，出现搭乘提示时按 F。每辆车限坐一位乘客，房间人数仍按两人计算。多人同时上车时，服务器按收到请求的顺序分配后座。
3. 车主负责移动和转弯，乘客随车移动，可切换视角。乘客再按 F 下车。收车、传送、换校区或离开房间会结束搭乘。

同伴头顶会显示昵称。请使用化名，避免填写真实姓名或联系方式。浏览器只在加入房间时把昵称发给服务器，其他同房玩家会看到。服务器仅在内存中保留在线状态。昵称最多 12 个字符，保留字母、汉字、数字、空格及 `_-·.`，过滤后为空时使用玩家编号。

默认仅监听本机回环地址。服务端口由 `PORT` 设置，页面位置可由 `INDEX_FILE` 设置。双击磁盘上的 HTML 文件时连接不到此服务。按 Ctrl+C 停止。

## 部署到 2 核 2 GB 的 Linux 服务器

推荐使用独立子域名，例如 `walk.example.com`。将其 DNS 解析到服务器。以下示例使用 Docker Compose 以及运行在宿主机上的 Caddy。公网 Web 流量走 80 和 443 端口，8787 保持本机访问。保留现有 SSH 管理通道和其他业务所用端口。

1. 从发布包中上传 `index.html` 和 `multiplayer/` 到同一目录。无需上传 `node_modules`、UE5 工程或角色素材包。
2. 进入服务器上的 `multiplayer/`，将下文的域名换成实际域名。首次执行会生成一个随机口令并保存在服务器本地的 `.env`。示例会保留已有的配置文件。
3. 验证房间状态，随后配置 HTTPS 代理。

```sh
cd multiplayer
chmod 644 ../index.html
umask 077
if [ ! -e .env ]; then
  printf 'PUBLIC_ORIGIN=https://walk.example.com\nJOIN_CODE=%s\n' "$(openssl rand -hex 16)" > .env
fi
docker compose config --quiet
docker compose up -d --build
curl -fsS http://127.0.0.1:8787/healthz
```

启动后健康检查返回 `{"ok":true,"capacity":5,"online":0}`。容器只读挂载上级目录的 HTML 文件，默认限制为 1 核、384 MiB。若服务器已有 Node.js，也可以省去容器，在同一目录执行 `npm ci --omit=dev --ignore-scripts` 和 `node --env-file=.env server.js`，通过自己的进程管理器保持运行。

把以下站点块合并到宿主机的 Caddyfile，换成与 `PUBLIC_ORIGIN` 一致的域名，并保留其他已有站点。

```caddyfile
walk.example.com {
    reverse_proxy 127.0.0.1:8787
}
```

按当前 Caddy 的管理方式检查并重载配置。使用系统服务和默认配置路径时，可以运行以下命令。

```sh
sudo caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile
sudo systemctl reload caddy
curl -fsS https://walk.example.com/healthz
```

在服务器上用私密编辑器查看 `.env` 中的 `JOIN_CODE`，私下交给朋友。五个人都用同一个 HTTPS 链接访问网站，并在网页上输入口令。请勿把口令放进网址、客户端代码、截图或仓库。网页文件可公开下载，口令只限制进入房间。

### 已有 Nginx 的情况

也可在现有 HTTPS 虚拟主机的 `server` 块内配置以下两段，替换同路径的重复配置。使用根域路径提供整个站点。需要保留原始 Host 和 Origin，允许 `/ws` 的 WebSocket 升级。

```nginx
location = /ws {
    proxy_pass http://127.0.0.1:8787;
    proxy_http_version 1.1;
    proxy_set_header Host $http_host;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_read_timeout 65s;
}
location / {
    proxy_pass http://127.0.0.1:8787;
    proxy_set_header Host $http_host;
    proxy_buffering off;
}
```

## 容量与维护

- **先看上行带宽。** 一个约 44 MB 的网页由五人首次同时打开时，服务器需发送约 220 MB。若带宽为 10 Mbps，仅传输这些数据理论上就需约 176 秒。可让大家提前轮流加载，或在有条件时对公开的 HTML 启用缓存。不要缓存 `/healthz` 或代理 `/ws` 的升级请求。
- **实测当前版本。** 在含 Node.js 与依赖的 `multiplayer/` 目录运行 `npm run load -- 45`。脚本会开一个临时回环服务，模拟 5 人并发读取网页、持续提交位置，核对每人收到的完整快照。要同时检查两辆车各带一名乘客，运行 `npm run load -- 45 --tandem`。报告包含独立服务进程的峰值内存、单核平均占用、同步数据量和每人收到的帧数。同步数据量不含 HTML、TLS 与 WebSocket 协议开销。此测试不测公网延迟或客户端 GPU 性能。
- **查看状态。** 使用 `docker compose ps`、`docker stats --no-stream` 或浏览器打开 `/healthz`。第 6 位玩家会收到房间已满的提示。断开时立即释放位置，意外失联通常在 15 至 30 秒的心跳检测后释放。
- **配置检查。** `PUBLIC_ORIGIN` 必须是地址栏中的 HTTPS 来源，末尾不带斜杠，非标准端口需包含端口号。非回环监听须显式设置来源和私人口令。口令长度为 8 到 64 个字符，首尾无空格，不能沿用本机演示值。登录失败时检查是否访问了正确的域名，健康检查通过但无法连接时检查代理的 Host 和 WebSocket 配置。
- **更新与换码。** 替换上级目录的 HTML、更新服务文件或修改 `.env` 后，执行 `docker compose up -d --build --force-recreate`。重启会断开当前房间，玩家重新打开页面后再加入即可。停服使用 `docker compose down`。

## 同步协议

浏览器与页面同源连接 `/ws`，首条 JSON 消息带有房间口令 `join` 和昵称 `name`。服务器以 `{"hello":1}` 的形式分配 1 至 5 的编号。随后客户端发送数值数组 `[x,y,z,yaw,speed,style,bike,grounded,steer,site]`，建议每秒发送 12 至 20 次。速度采用米每秒，有效值为 −20 至 20。

请求上车使用 `{"ride":2}`，数字为车主编号。发送 `{"ride":0}` 解除搭乘。服务端检查双方落地状态、角色是否骑车、校区、距离和座位占用情况，返回 `rideResult` 字段，可能值为 `ok`、`off`、`full`、`far`、`unavailable`。乘客坐稳后，服务端采用车主的位置和速度，同时保留乘客自己的角色。

快照包含 `players`、`names` 和 `seats`。每个玩家保留最新一帧，在提交的数值数组前加上编号。以下示例中，2 号搭乘 1 号的自行车。

```json
{
  "players": [[1,280,0.18,-223,1.57,12,1,1,1,0,0],[2,280,0.18,-223,1.57,12,0,0,1,0,0]],
  "names": {"1":"阿林","2":"小石"},
  "seats": {"2":1}
}
```

单条消息上限 512 字节，持续发送上限每秒 30 条。初次连接应在 5 秒内提交口令。关闭码 4001 表示口令错误或超时，4002 表示满员，4003 表示数据格式或发送频率异常。
