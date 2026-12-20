# MotionLab Cloud

独立的 Blender 4.5.9 LTS 动态雕塑模板。使用 Cycles CPU 与 OpenImageDenoise，保留原工程的 35 层瓷环、黄铜、暖橙核心和 10 秒循环。无显示器、GPU 或 Windows 路径依赖。

## 首次设置

在 Codex 网页创建独立云环境，选择本仓库 main 分支，使用默认 Linux x86_64 Ubuntu 镜像。自定义 Setup script 填入以下命令。脚本在仓库根目录运行，可重复执行。若初始目录为仓库上一级，自动进入子目录。

    if [ -f setup.sh ]; then bash cloud.sh; else bash blender/cloud.sh; fi

安装时仅需依赖下载。云端使用预装 uv、FFmpeg、FFprobe、Python 3.11 和 PyPI bpy==4.5.9，cloud.sh 创建适配本项目参数的无界面启动器后调用 setup.sh。没有 Blender 图形界面。运行渲染无需联网。无需 Secrets。安装脚本在容器中安装 packages.txt 列出的缺失包，要求 apt 可用且有安装权限。如需独立 Linux 发行包，可在干净环境单独运行 bash setup.sh，Blender 下载到用户目录并校验 SHA-256。若下载受限、无安装权限或架构不符，检查设置日志。不要在个人电脑上提权。环境更新后重新构建缓存。看到 144 256 3 3 且退出码为零表示安装自检通过。发布环境后手机选择 Cloud 和该环境。

## 手机任务示例

> 生成 27 层粉色金属方块，暗光，反转，远景。运行 preview，返回可下载 MP4 和工程。

> 用相同描述运行 full，检查 300 帧并交付原尺寸视频和工程。

预设关键词包括数字加层（7 至 61）、方块、蓝、粉、金属、暗光、白背景、环绕、推近、远景、反转。其他词不会自动生成新模型。需要新主题时可要求 Codex 先改脚本。

## 仓库根目录命令

    python3 run.py smoke check
    python3 run.py build scene "35层冰蓝瓷环，环绕推近"
    python3 run.py preview sample "27层粉色金属方块，暗光，反转，远景"
    python3 run.py full film "27层粉色金属方块，暗光，反转，远景"

smoke 生成 3 帧 144×256 短片。build 只生成工程。preview 输出 270×480、6 fps、60 帧。full 输出 1080×1920、30 fps、300 帧、16 采样。均无声。预览和自检的工程仍保留完整时间轴和原分辨率，但采样较低。正式输出请用 full。

结果在 renders/名称/，含 Orbit.blend、job.json，视频模式还有 Orbit.mp4、probe.json、times.csv 和 frames。脚本使用 Python 3.9+ 标准库。可通过 BLENDER 指定可执行文件。FFmpeg 和 FFprobe 须在 PATH 中。续渲需保持名称、模式、描述、源代码和工作区不变，避免同时运行同名任务。云 CPU 速度和任务配额不确定，先测预览，及时下载文件。不要依赖临时容器永久保存结果。


## 开发状态与许可证

当前为早期命令行工具。冒烟渲染和诊断预览已经本地输出并通过完整解码；指定版本的全新安装、启用降噪的预览和正式成片仍待验证。GitHub Actions 已配置，不代表已经运行成功。

[English README](../README.md) · [安装](INSTALL.md) · [架构](ARCHITECTURE.md) · [智能体任务接口](AGENT_JOBS.md) · [贡献指南](../CONTRIBUTING.md) · [组件许可证](../LICENSE.md)
