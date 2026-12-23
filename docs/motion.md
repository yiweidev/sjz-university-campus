# 石院漫游 0.5 · 网页角色的走跑动作

## 动作数据与署名

[Open Motion Project](https://accad.osu.edu/research/motion-lab/mocap-system-and-data) 由 The Ohio State University 的 Advanced Computing Center for the Arts and Design（ACCAD）发布，采用 [Creative Commons Attribution 3.0 Unported](https://creativecommons.org/licenses/by/3.0/) 授权。本项目使用两位演员的真人动作捕捉，做了选段、镜像、降噪、循环、比例调整和骨骼重定向。动作作者和授权适用于表中各片段及其衍生动作数据，角色模型另有 [CC BY 4.0 署名](../人物接入说明.md)。

| 角色 | 学校原始数据包 | 步行 / 跑步 |
| --- | --- | --- |
| Girl 5 | [Female1_bvh.zip](https://accad.osu.edu/sites/accad.osu.edu/files/Female1_bvh.zip) | `Female1_B03_Walk1.bvh`、`Female1_C03_Run.bvh` |
| Boy 7 | [Male1_bvh.zip](https://accad.osu.edu/sites/accad.osu.edu/files/Male1_bvh.zip) | `Male1_B3_Walk.bvh`、`Male1_C03_Run.bvh` |

上表的 BVH 采样率为每秒 30 帧。仓库中保留了[动作曲线](../src/mocap.json)与[处理工具](../scripts/capture_motion.py)。游戏加载时无需连接动捕数据库，原始数据包也不用放进网站。分发这些动作或改编版本时请保留作品名、作者、来源、许可链接及改编说明。

## 从原始数据重建

下载上表两个 ZIP 并保持原文件名，将它们放在同一目录。安装项目所需的 NumPy 和 SciPy 后，在仓库根目录执行下列命令，最后一个参数换成自己的下载目录。

```powershell
py -3.11 scripts/capture_motion.py "D:\Motion"
```

脚本会核对原始文件摘要，按 BVH 层级解算每帧的关节位置，并把采样结果从厘米转换为米。剪辑时以同一只脚的两次着地作为一个周期，用左右镜像和多次迈步的平均值减轻落脚偏差。跑步片段较短，采用完整步幅与镜像处理。最后将 4 套循环各重采样为 32 个姿态，滤除高频抖动。

每个姿态包含 15 个通道，依次是骨盆横移、起伏、转向和侧倾，背部俯仰、肩线转向和侧倾，上臂摆动、肘部弯曲和手部横向偏移，脚掌俯仰、踝部纵向位置和抬升、膝部纵向位置及踝部横移。数值以米、弧度为单位，放大一万倍后取整保存。重新运行网站构建即可使用新的数据。

## 在游戏中如何应用

[动作采样模块](../src/motion.js)根据移动速度混合步行与跑步。躯干、肩膀和骨盆可独立转动，手腕由上臂角度和肘部屈伸计算。双脚以世界移动距离推进动作相位，支撑期反向抵消前进位移，脚跟与前脚掌交替支撑，离地后由动捕曲线控制摆动。鞋底轮廓来自两位角色的网格测量，脚跟高度和鞋长分别适配。

[角色控制器](../src/avatar.js)与[骨架解算](../src/selected.js)将上述目标映射给校园角色的关节。骑行、搭乘与跳跃仍由游戏里的程序姿态控制，倒退为同一步态反向播放。当前实现针对网页端。转身、急停、台阶和网络延迟仍可能带来小幅滑步。
