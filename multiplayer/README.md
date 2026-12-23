# 石院漫游 · 公共校园与好友房

进入联机网页，填写昵称并选择角色后，所有人默认在同一个公共大厅。希望单独游玩时，一人创建好友房，将 10 位房码私下发给朋友。朋友在联机菜单输入房码加入。可随时返回公共校园。最后一人离开后，好友房及房码自动失效。重启服务也会清空房间。

大厅和好友房均未设置固定人数上限。每人在同一校区的 72 米内最多同步 8 位同伴，优先显示附近可以搭乘的自行车。人群密集时，两位玩家看到的同伴可能不同。房间人数、当前校区人数、画面中的人数可以不同。静态托管无法运行联机服务，UE5 Windows 版独立运行。

## 本地验证

将已生成的 `index.html`、`assets-v5/` 和 `multiplayer/` 放在同一层。使用 Node.js 22 或 24，在项目根目录运行以下命令。

```sh
cd multiplayer
npm ci --ignore-scripts
npm test
npm start
```

打开 [本机游戏](http://127.0.0.1:8787)，用两个窗口分别选择角色。在出生点查看对方的昵称。一人创建好友房后，另一人应在大厅看不到他。输入房码加入后，双方应能再次看见对方。用第三个窗口检查大厅与好友房相互隔离。

1. 车主落地后按 B 召唤自行车。同行者步行到车主 2.8 米内，按 F 上车。每辆车只有一个后座，先到先得。
2. 车主骑行，乘客跟随移动，乘客可按 F 下车。收车、换校区、远距离传送或离开房间会结束搭乘。
3. 停服可按 Ctrl+C。默认仅监听本机，端口由 `PORT` 设置，`INDEX_FILE` 可指定页面绝对路径。资源目录与页面同级。

建议使用昵称，避免透露真实信息。在线状态只保留在服务内存中。附近同房玩家会看到昵称，最多 12 个字符。任何拿到房码的人都能加入对应的房间。当前位置由客户端上报，服务端不裁决碰撞，也没有账号或存档同步。

## Linux 部署

将生成的页面、页面引用的全部 `assets-v5/*.bin` 和 `multiplayer/` 上传，保持目录层次不变。无需上传本地依赖或 UE5 工程。以下命令在服务器项目根目录执行，域名应与浏览器地址栏中的 HTTPS 来源完全一致，末尾不要添加斜杠。若使用非默认端口，需要包含端口号。

```sh
cd multiplayer
export PUBLIC_ORIGIN=https://qihangvip.cn
docker compose config --quiet
docker compose up -d --build --force-recreate
curl -fsS http://127.0.0.1:8787/healthz
```

可以将 `PUBLIC_ORIGIN=https://qihangvip.cn` 写入服务器上 `multiplayer/.env` 持久化。容器默认限制 1 核和 384 MiB，端口仅绑定宿主机回环地址。页面与资源目录只读挂载，需保证容器内 node 用户可读。也可直接运行 `npm ci --omit=dev --ignore-scripts` 和 `node server.js`，保留上面的环境变量并用进程管理器守护。每个域名运行一个服务实例，以便访客进入同一大厅。

若使用已有的 Nginx HTTPS 虚拟主机，合并以下配置，避免与已有 location 重复。保留浏览器的 Host 和 Origin，允许升级 /ws 连接。若 Caddy 负责 HTTPS，站点块内使用 `reverse_proxy 127.0.0.1:8787` 即可。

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

检查代理配置并重载后，请求 [健康检查](https://qihangvip.cn/healthz)。空服预期返回 `{"ok":true,"capacity":null,"online":0,"protocol":2}`。online 为所有房间在线人数之和。再打开首页检查资源请求及双窗口联机。若健康检查正常但联机失败，检查 HTTPS 来源、Host 和 WebSocket 升级配置。

发布时先上传新版带哈希的资源，再切换页面和服务。替换挂载文件后重建容器以读取新文件。首页支持 ETag 重新验证，资源文件可缓存一年，同一文件名的内容应保持不变。保留前一版资源以兼容已打开的页面和回滚。不要缓存 /healthz 或 /ws。

## 性能与实测

在 `multiplayer/` 执行命令。前两个参数分别为持续秒数、模拟玩家数，加上 `--tandem` 后每三人中前两人组队骑车。测试只启动临时回环服务，读取一次页面和所有引用的资源，再模拟同校区密集移动，验证近邻帧、乘客与车主的位置和速度一致。

```sh
npm run load -- 10 6 --tandem
npm run load -- 10 20 --tandem
npm run load -- 10 50 --tandem
```

Windows 本机 Node.js 24.15.0 样本，各档测量 10 秒，客户端每 50 毫秒尝试更新一次。

|同场人数|后座乘客|每人收到帧数|入站 kbps|出站 kbps|服务峰值 RSS MiB|平均单核占用|
|---:|---:|---:|---:|---:|---:|---:|
|6|2|119|58.8|68.5|65.8|2.7%|
|20|7|119|194.8|375.8|66.7|2.8%|
|50|17|120|493.1|1084.5|69.8|2.8%|

内存为独立服务进程从启动起的峰值，含静态资源预检。流量与 CPU 采样仅覆盖持续移动阶段，流量统计只含应用消息。公网还需考虑 TCP、TLS、WebSocket、静态文件、代理及其他服务的开销。该测试未覆盖大批玩家同时下载、长时间稳定性、手机渲染或公网延迟。不能从本机结果推断 2 核 2 GB 服务器一定能承载的在线人数。

本次页面与全部引用资源合计约 7.16 MB。若 50 人首次完整下载且无缓存或额外压缩，需传输约 358 MB。可用 `docker stats --no-stream` 和云主机出站带宽监控核对实际负载。测试脚本限制单批 2 至 96 个连接，以匹配新建连接的突发配额。持续建立新连接过快可能收到 HTTP 429。正常断开时立即释放座位，意外断网通常在 15 至 30 秒后由心跳清理。

## 同步协议 v2

浏览器同源连接 `/ws`，在 5 秒内发送 `{"join":"public","name":"小石","compact":1}`，大厅回复形如 `{"hello":1,"room":""}`。发送 `{"create":true}` 创建好友房，发送 `{"room":"ABCDEFGH23"}` 加入已有房间，发送 `{"room":""}` 返回大厅。切换成功时采用新 hello 编号，清空旧房间状态并重发位置。失败时返回 roomError 字段，missing 表示房间不存在，later 表示操作过快。

客户端发送 `[x,y,z,yaw,speed,style,bike,grounded,steer,site]`，建议每秒 12 至 20 次。上车发送 `{"ride":2}`，数字为车主编号。下车发送 `{"ride":0}`。rideResult 可能为 ok、off、full、far、unavailable。单条消息最多 512 字节，持续发送上限每秒 30 条。关闭码 4001 表示首次加入超时或格式错误，4003 表示消息格式或速率异常。

服务约每秒分发 12 次。紧凑模式下，元数据 online、campus、names、seats 在变化时以 JSON 发送。seats 从乘客编号映射到车主编号。位置采用小端二进制，每人 20 字节，顺序为编号 uint32、x 和 z 毫米 int32、y 厘米 int16、朝向乘 10000 的 int16、速度毫米每秒 int16、转向乘 100 的 int8、标志位 uint8。标志最低四位依次代表 style、bike、grounded、site。场景静止时降低发送频率。省略 compact 时，位置以 JSON 的 players 数组发送，每一项在原始数值数组前加上玩家编号。
