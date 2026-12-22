# 石家庄学院 · 双校区三维漫游

[打开校园漫游](https://yiweidev.github.io/sjz-university-campus/) · [下载离线单页](https://github.com/yiweidev/sjz-university-campus/raw/refs/heads/main/index.html) · [建模依据](docs/建模依据.md) · [短片分镜](docs/B-镜头设计.md)

![南校区三维导览界面](qa/south.png)

从东门石刻出发，沿广场前往图书馆，或切换到北校区，在庭院和楼群之间寻找地标。两个校区共设 22 个导览点。网页内嵌模型、导览信息和脚本，保存 `index.html` 后可以断网打开。使用支持 WebGL 2 的浏览器。

| 操作 | 电脑 | 触屏 |
| --- | --- | --- |
| 环视 | 按住左键拖动 | 单指拖动 |
| 平移和缩放 | 右键拖动和滚轮 | 双指移动和捏合 |
| 查找建筑 | 点击地标或使用搜索 | 点按地标或使用搜索 |
| 展示 | 自动漫游、全景、俯瞰、净览 | 同左 |

| 北校区 | 夜景 |
| --- | --- |
| ![北校区](qa/north.png) | ![夜景](qa/night.png) |

## 从源码构建网页

已提供 `model/campus.glb` 和 `data/points.json`。构建网页只需 Node.js 和 npm。本项目用 Node.js 24 测试。所有命令均在项目根目录执行。

```sh
npm ci
npm run build
```

根目录的 `index.html` 供 GitHub Pages 发布，`dist/A-石家庄学院校园漫游.html` 可单独拷走。两份文件内容相同。修改交互逻辑请看 [app.js](src/app.js)，界面与样式在 [HTML 模板](src/index.html)，[构建脚本](scripts/build.cjs)负责压缩并嵌入模型和依赖。

## 重新生成校园模型

使用 Blender 5.2.6 LTS 的后台进程。以下为 Windows PowerShell 示例，假定 `blender` 可从命令行调用。校名默认使用系统楷体，可设置环境变量 `CAMPUS_FONT` 指向本机包含中文字形的字体文件。字形在保存前转换为网格。

```powershell
blender -b --factory-startup --python-exit-code 1 -P scripts/site.py
npm run build
```

- [基础几何与材质](scripts/base.py) · [南校区地标](scripts/campus.py) · [北校区](scripts/north.py) · [运动场](scripts/sport.py) · [树木](scripts/flora.py) · [场景组合与导出](scripts/site.py)
- 生成 `dist/A-石家庄学院校园沙盘.blend`、GLB 模型及导览数据。导出时将覆盖同名产物，手工修改的工程请另存。
- [A 验收记录](docs/A-验收.md)含交互范围、模型统计及当前局限。运行以下测试需要 Python 3.11 和本机 Chrome。触控测试使用浏览器模拟。

```powershell
py -3.11 -m pip install -r requirements.txt
py -3.11 scripts/check_web.py
py -3.11 scripts/touch.py
py -3.11 scripts/verify_a.py
```

## 动画短片《纸飞机的三十秒》

![纸飞机飞越校门](qa/film/cover.jpg)

暖橙色纸飞机掠过东门、尚知楼、图书馆、尚学楼和田径场，最后在南校区上空飞出画面。[18 张成片抽帧](qa/film/contact.jpg) · [B 验收记录](docs/B-验收.md)

仓库提供相机、纸飞机、配乐与剪辑源码。可从上一步生成的 A 工程重建 B。先安装上面的 Python 依赖。字幕使用 Windows 的楷体、微软雅黑和 Arial。图像序列约占 3.61 GB，建议为渲染和合成预留至少 5 GB。900 帧均由 Blender 渲染。

```powershell
blender -b "dist/A-石家庄学院校园沙盘.blend" --python-exit-code 1 -P scripts/flight.py
blender -b "dist/B-纸飞机的三十秒.blend" --python-exit-code 1 -P scripts/clearance.py
blender -b "dist/B-纸飞机的三十秒.blend" -s 1 -e 900 -a
py -3.11 scripts/score.py
py -3.11 scripts/edit.py
py -3.11 scripts/verify_film.py
```

[飞行脚本](scripts/flight.py)生成带关键帧的工程。[配乐脚本](scripts/score.py)合成器乐、折纸声与风声。[剪辑脚本](scripts/edit.py)通过 imageio-ffmpeg 加入字幕和折纸转场，生成 `dist/B-纸飞机的三十秒.mp4`。影片规格为 2560 × 1440、30 fps、30 秒。只改音乐或字幕时可复用相同的 PNG 序列。

## 资料和署名

本项目为非官方课程展示。地形按平面处理，建筑位置、高度、立面和部分用途为近似重建，不适用于测量或精确导航。未建模室内及周边城市。

- 地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。`geo` 中保留用于核对方位的两个区域摘录。
- [来源表](docs/source-ledger.csv)和[控制点记录](docs/city-brief.json)说明了观察依据和推定范围。来源表的 JPG 路径是本地资料编号。校方照片、相册、卫星影像和字体文件均未随仓库分发，构建无需原图。
- 网页使用 Three.js、fflate，许可文本已内嵌于单页。制作流程使用 Blender、[city-sandbox](https://github.com/Kyrieai-lab/city-sandbox) 和自编脚本。
