# 石院漫游 1.0 · 双校区实机导览与资料边界

![从珠峰大街看向南校区东门](../qa/v10-towards-gate.jpg)

[进入校园](https://qihangvip.cn/) 后按 **Q**，选择下文的站名。选点会把人放在门外，入内和上下台阶都用正常步行。手机请横屏打开校园护照。以下图片均截自网页第一人称视角。

## 南区生活区

| 第一食堂入口 | 第一食堂就餐区 | 第二食堂打饭窗口 |
| --- | --- | --- |
| ![台阶和门廊](../qa/v10-dining1-front.jpg) | ![连体桌椅和顶灯](../qa/v10-dining1-seats.jpg) | ![价目灯箱与刷卡机](../qa/v10-dining2-counter.jpg) |

两座食堂入口朝南。沿中央过道走到北墙的八个窗口，向西可找到餐盘回收口和洗手区。外墙分格、通高门厅、屋檐、机组与排风单独建模。餐别、菜价和刷卡设备供场景展示。两处开放范围均为首层。

| 生活区东侧街铺 | 生活服务楼 |
| --- | --- |
| ![蜜雪冰城和取餐窗](../qa/v10-mixue.jpg) | ![快递驿站和自提柜](../qa/v10-parcel.jpg) |

商业街提供蜜雪冰城、校园超市、快递驿站柜和自动售货机的门头与街景。原有南门好想来仍可进店购买零食。新增街铺和生活服务楼没有开放店内购物。

## 运动场、教学组团和街道

| 文体中心看台与钢桁架 | 球场中圈 | 室外乒乓球台 |
| --- | --- | --- |
| ![看台与顶灯](../qa/v10-arena-court.jpg) | ![木地板球场](../qa/v10-arena-basket.jpg) | ![室外球台](../qa/v10-ping-pong.jpg) |

文体中心入口朝运动场。从西面七级踏步登上入口平台，穿过看台间的通道，可走到篮球场中圈。羽毛球划线、篮球架、记分牌、金属弧顶与灯带随模型导出。运动场边补入单双杠。西侧教学组团和主教学楼院落重点重建窗带、门斗、二层连接翼、采光楼梯间、屋顶及室外机，西侧组团未开放新室内。

| 西侧教学组团 | 透景围墙 | 公交站 |
| --- | --- | --- |
| ![连廊](../qa/v10-west.jpg) | ![砖柱、铁艺与绿化](../qa/v10-fence.jpg) | ![石家庄学院站](../qa/v10-bus.jpg) |

南区东门外沿人行横道可以穿过珠峰大街，南门外可以走到学苑路对侧，北区校门外可以穿过裕华东路。分车带在过街处留出通道。入口设置车辆道闸和行人闸机，两区补入路口导向标、宣传栏、分类桶、绿篱和石桌凳。校外可行走范围到道路及附近人行道为止，远处楼群只构成背景。公交车和路边车辆为静态模型。

| 珠峰大街 | 裕华东路 |
| --- | --- |
| ![向东北看珠峰大街](../qa/v10-boulevard.jpg) | ![北门道路界面](../qa/v10-yuhua.jpg) |

## 北区室内与院落

| 综合楼内的阶梯讲堂 | 图书馆入口 | 图书馆首层阅览厅 |
| --- | --- | --- |
| ![阶梯讲堂](../qa/v10-north-auditorium.jpg) | ![北图](../qa/v10-north-library-front.jpg) | ![阅览与服务台](../qa/v10-north-library-lobby.jpg) |

两处均由北向南进入。综合楼从中央门厅沿阶梯通道走到讲堂前排，北图从服务台走至书架和阅览桌。东、西院落、南侧折线楼群和运动场西侧场馆补入立面与入口构件。北区公寓增加阳台、采光窗和单元门斗，[北区学生餐厅](../qa/v10-north-food.jpg)更新外观与门头。

## 建模依据与边界

- [学校章程第三条](https://www.sjzc.edu.cn/columns/8a9d367e-4afa-4e8e-9663-fed9c3894850/index.html)列出南校区珠峰大街 288 号、北校区裕华东路 258 号。本版按北门邻接的裕华东路建模，未依据另一个地址推断第二条平行道路或增设校门。
- [蜜雪冰城 OSM 节点](https://www.openstreetmap.org/node/9650894563)位于东经 114.5959077°、北纬 38.0137443°。按仓库 [GeoJSON](../geo/s-osm.geojson) 和南区投影，点位落在场地坐标约 (606.77, 1090.44) 的临街建筑内。门头随临街立面布置，点位不能确定店铺宽度和装修。地图数据 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，采用 ODbL。
- 建筑体量、颜色及场地关系参考[校园相册](https://eduip.cn/index/School/index/school_id/626)、[图书馆介绍](https://lib.sjzc.edu.cn/columns/a2a154c4-9ba0-4830-b65a-4e39c8caf11b/index.html)、[体育学院](https://www.sjzc.edu.cn/tyxy/col/1632987819101/index.html)和[既有建模依据](建模依据.md)。[公交站名线索](https://cha.zuzuche.com/bus/25z2.html)仅用于站牌，未模拟实时线路或班次。
- [后勤通知](https://hq.sjzc.edu.cn/columns/d6cf19c3-30db-479e-b9f1-4c8c98f68a34/202509/17/aa9af01b-769b-4d31-aebc-d9ad0f4d5e7c.html)可佐证餐厅和楼层用途，无法确认两栋建筑分别对应“第一食堂”和“第二食堂”。这些名称是本版导览名。[校报第三版](https://www.sjzc.edu.cn/download.jsp?pathfile=%2Fxcb%2Fatm%2F7%2F20230703163234917.pdf#page=3)将行知讲堂与教师职业技能实训中心关联。综合楼门厅直达讲堂是本版的游览路线设计，实际连接关系待核实。
- 模型采用米制坐标，缺少全校竣工图和逐层实测。球馆屋架与看台、窗格、设备、室内陈设、围墙分段、道路断面与远景楼高均含推定。仅供校园漫游和展示。

## 两校区沙盘

| 南校区 | 北校区 |
| --- | --- |
| ![南校区沙盘](../qa/v10-overview-s.jpg) | ![北校区沙盘](../qa/v10-overview-n.jpg) |

## 构建与验证

在 Windows 上使用 Blender 5.2.6、Node.js 24、Python 3.11 与 Chrome。已包含 GLB 时，可跳过两条 Blender 命令直接重建网页。联机服务部署见[单独说明](../multiplayer/README.md)。

~~~powershell
blender --factory-startup -b --python-exit-code 1 -P scripts/site.py
blender --factory-startup -b "dist/石院漫游-1.0-双校区.blend" --python-exit-code 1 -P scripts/ue_export.py
py -3.11 UE5/CampusWalk/verify_data.py
npm ci
npm run build
py -3.11 scripts/web_bundle.py
npm --prefix multiplayer ci --ignore-scripts
npm --prefix multiplayer test
node multiplayer/server.js
~~~

保持服务运行，在另一个终端验证。将下列网址改为其他测试源时，请保留结尾斜杠。

~~~powershell
py -3.11 -m pip install -r requirements.txt
py -3.11 qa/interiors10.py http://127.0.0.1:8787/
py -3.11 qa/streets10.py http://127.0.0.1:8787/
py -3.11 qa/room_test.py
node multiplayer/load.js 8 6 --tandem
~~~

- [室内测试](../qa/interiors10.py)从护照实际点击，按键走过门槛、台阶和通道，断言楼面高度、到达与返回。 [街道测试](../qa/streets10.py)从三个校门往返对街，验证商业点位和街景分组，再检查南北区沙盘能否隐藏街区远景并恢复完整树木批次。附加街景镜头使用固定机位。加 `--fast` 跳过生成截图。
- 1.0 场景统计为 32 个导览点、2,158 棵实例树、约 386 万个三角面（按全场景实例展开）。[法线打包](../scripts/normal10.py)以归一化有符号字节保存法线，保留原位置精度。GLB 由 100,431,536 字节降至 71,762,900 字节。网页地图从 0.9 的 4,486,954 字节变为 4,681,417 字节，增加约 4.3%。两位角色各有独立资源，首屏与缓存命中时的下载量不同。
- 远景楼群、字牌及纯装饰构件从网页碰撞查询中剔除。按校区、距离、高度控制室内和街区可见性，近景树叶按画质和视锥筛选。程序化玻璃反射、雾、墙基和家具接触阴影随客户端绘制，无新增外部重贴图或音频。高空沙盘隐藏远景，避免遮挡导览点。
- SCV3 共 534 段、3,087,613 个三角面。校验覆盖 12 个站点与南图八层 286 个碰撞采样。Windows Shipping 版做过打包、压缩包完整性和离屏启动检查。五处室内的实际步行自动化在网页端完成。UE 版为单机，联机和课间系统见网页版。
- 本地六客户端、两位后座乘客、8 秒短测中，中继进程峰值 RSS 约 67.1 MiB，出站事件载荷约 69 kbps。测试不含首屏静态文件传输，不能推算公网极限并发。服务器沿用原房间协议。
- `scripts/web_bundle.py` 根据页面引用筛选三份资源，核对哈希、gzip 与 ZIP 完整性，产物为 `dist/石院漫游-1.0-Web静态站.zip`。静态包的 `healthz` 文件标记单人模式，联机版沿用服务器的实时接口。需公共校园和好友房时，另行启用 WebSocket 中继。
