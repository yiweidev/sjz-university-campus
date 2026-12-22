# 石院漫游 · 纸飞机寻迹 · 0.4

[女生第一视角](https://yiweidev.github.io/sjz-university-campus/?view=first&student=girl) · [男生第一视角](https://yiweidev.github.io/sjz-university-campus/?view=first&student=boy) · [第三人称探索](https://yiweidev.github.io/sjz-university-campus/) · [俯瞰双校区](https://yiweidev.github.io/sjz-university-campus/?map=1)

![从南校区东门进入校园](qa/v4gate.jpg)

从石家庄学院南校区东门出发，步行穿过广场，在图书馆前留影。按 N 切换到北校区，骑车去生活区看夜景。双校区有 22 个沙盘导览点和 12 个纸飞机打卡点。

## 开始探索

输入昵称，选一位同学，可以勾选第一人称出发。网页版右侧的画质按钮可在清晰、超清和流畅之间切换。右上角可选人物视角、打开打卡册、切换日夜或回到沙盘。网页把场景、两位角色和运行代码打包在同一个 [index.html](https://github.com/yiweidev/sjz-university-campus/raw/refs/heads/main/index.html) 中，下载后可用支持 WebGL 2 的浏览器离线游玩。UE5 版为 Windows 单人游戏。

| 操作 | 键鼠 |
| --- | --- |
| 移动和环顾 | WASD，网页拖动画面，UE5 移动鼠标 |
| 散步、跑步与跳跃 | 默认每秒 1.65 米，按 Shift 跑步，空格跳跃 |
| 换人和视角 | C 换角色，V 切换第一与第三人称，G 切换广角 |
| 自行车 | B 召唤或收回，W 前进，A 和 D 转弯，S 减速或后退，空格刹车，Shift 加速。直行目标速度为每秒 12 米，加速为 17 米 |
| 人像模式 | 附近没有空后座时按 F 切换，C 换角色，网页按空格保存照片 |
| 集章 | 走到地标 8 米内按 E，网页按 M 查看进度 |
| 传送 | T 打开地图，点选空地。数字 1 到 6 选择站点，N 切换校区，R 回南校区东门 |

| 入校选人 | UE5 骑行 |
| --- | --- |
| ![选角](qa/v4welcome.jpg) | ![骑行](qa/ue-cycle.png) |

## 五人网页同行

![骑车同行](qa/room_tandem.jpg)

司机按 B 叫出单车，另一位步行的玩家在同一校区靠近到 2.8 米内后按 F 或点屏幕上的提示搭乘。每辆车可以带一名乘客，乘客再按 F 下车。司机收车、断线或跨校区时自动解除搭乘。


[部署指南](multiplayer/README.md) 包括 Node.js、Docker、Caddy 和 Nginx 配置。GitHub Pages 提供单人版。联机使用独立服务，在服务端域名下点击「角色 · 联机」并输入房间口令，最多五人同游。客户端负责渲染，服务端每秒约 12 次同步位置、朝向、角色和动作。打卡进度分别保存在各自浏览器里。该模式适合朋友小组，未实现跨端存档或服务端物理判定。

```sh
cd multiplayer
npm ci --ignore-scripts
npm test
npm start
```

本机打开 [127.0.0.1:8787](http://127.0.0.1:8787/)，本地演示口令见部署指南。生产环境需配置单独的口令和 HTTPS 域名。

## 从源码重建

仓库已包含校园 GLB 和带骨骼的两位角色，重建网页无需下载原始模型。用 Node.js 24 在项目根目录执行以下命令。

```sh
npm ci
npm run build
npm run atelier
```

生成的网页为根目录 `index.html` 和 `dist/石院漫游-双人设试玩.html`。试衣间为 `dist/石院漫游-角色试衣间.html`。网页动作与蒙皮逻辑见 [avatar.js](src/avatar.js) 和 [selected.js](src/selected.js)。[联机客户端](src/room.js) 和 [房间服务](multiplayer/server.js) 使用同源 WebSocket。

- [UE5.9 源码与打包说明](UE5/CampusWalk/README.md) 包含 Windows Shipping 构建流程。项目下的 Content 已含运行数据、贴图和材质。可执行程序与引擎运行库不写入 Git 历史。
- [双角色说明](人物接入说明.md) 介绍如何从作者原始静态模型重新绑骨和导出。发丝、裙摆和手部使用骨架与程序变形，部分姿态仍有接缝或接触面的局部重叠。
- [建模依据](docs/建模依据.md) 和 [来源表](docs/source-ledger.csv) 记录推定细节。重新制作校园可在 Blender 5.2.6 后台运行 `scripts/site.py`，再对生成的校园工程运行 `scripts/ue_export.py`。如修改站点，运行 `scripts/stops.py`。原始纸飞机影片与首版沙盘见 [初版项目](https://github.com/yiweidev/sjz-university-campus/tree/20913ac)。
- 在 Windows 安装 Chrome 和 Python 3.11 依赖后，运行下列命令检查步行、拍照、触屏、联机及 UE5 数据。房间集成测试还需要先在 multiplayer 安装依赖。

```powershell
py -3.11 -m pip install -r requirements.txt
py -3.11 qa/walk04.py
py -3.11 qa/play.py
py -3.11 qa/touch-play.py
py -3.11 qa/room_test.py
py -3.11 UE5/CampusWalk/verify_data.py
```

## 录制第一视角短片

![第一人称实机分镜](qa/first-person.jpg)

[分镜与相机](scripts/pov.js) 由女生与男生接力，走过南北校区。重建网页后，先合成配乐再运行录制脚本。短片为 1920 × 1080、30 帧每秒、时长 30 秒。双人同行是独立的 13 秒展示片。

```powershell
py -3.11 scripts/score.py
py -3.11 scripts/pov_film.py
py -3.11 scripts/duo_film.py
```

## 资料和署名

本项目为非官方课程展示。校园为近似重建，缺少室内设施和周边城市，不适合测绘或精确导航。

- 立面和校门参考了[校园实景相册](https://eduip.cn/index/School/index/school_id/626)与[图书馆介绍](https://lib.sjzc.edu.cn/columns/a2a154c4-9ba0-4830-b65a-4e39c8caf11b/index.html)。红砖、石板、玻璃和天空通过程序材质绘制。
- 地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。
- [Stylized Anime Japanese High School Girl 5](https://sketchfab.com/3d-models/stylized-anime-japanese-high-school-girl-5-1bba2b91675f45b3af1fb13cd4b0890f) 与 [Stylized Anime Japanese High School Boy 7](https://sketchfab.com/3d-models/stylized-anime-japanese-high-school-boy-7-b1c1040f205447b482298a6e350dd04a) 由 Reddit Rabbit（suzuart）创作，采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。校园版调整了尺寸、朝向、骨架、服装、蒙皮、贴图和动作。
- 网页使用 Three.js、fflate 和 three-mesh-bvh，许可文本随网页附带。模型制作使用 Blender、[city-sandbox](https://github.com/Kyrieai-lab/city-sandbox) 和项目脚本。
