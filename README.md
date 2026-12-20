# MotionLab Cloud

MotionLab Cloud is a command-line Blender template for creating a ten-second, vertical looping sculpture animation. It generates an editable Blender file and verifies a silent H.264 MP4. It runs locally or in a compatible Linux cloud workspace; there is no hosted service and no model account required.

[中文说明](docs/README.zh-CN.md) · [Installation](docs/INSTALL.md) · [Architecture](docs/ARCHITECTURE.md) · [Agent job interface](docs/AGENT_JOBS.md) · [Contributing](CONTRIBUTING.md)

## Quick start

On a disposable Debian/Ubuntu Linux x86-64 workspace, install Blender 4.5.9 LTS with `bash setup.sh`, or point `BLENDER` at a compatible existing installation and install FFmpeg with libx264 (plus FFprobe). See [installation instructions](docs/INSTALL.md).

```sh
python3 run.py smoke check
python3 run.py build scene "35层冰蓝瓷环，环绕推近"
python3 run.py preview example "27层粉色金属方块，暗光，反转，远景"
python3 run.py full film "27层粉色金属方块，暗光，反转，远景"
```

| Mode | Output |
| --- | --- |
| `smoke` | 144×256, 3 fps, 3 frames |
| `preview` | 270×480, 6 fps, 60 frames |
| `full` | 1080×1920, 30 fps, 300 frames |
| `build` | Editable Blender project only |

Find outputs under `renders/<name>/`: `Orbit.blend`, `job.json`, and, for render modes, `Orbit.mp4`, `probe.json`, `times.csv` and PNG frames. Preview first; full renders consume much more CPU time and disk space. Pick a new job name to change the brief or mode. Identical jobs may resume from an existing frame cache; do not run the same name concurrently.

The supported prompt vocabulary is currently Chinese keyword presets, not generative modeling: layer count (`层`, clamped 7–61), blocks (`方块`), blue (`蓝`), pink (`粉`), metal (`金属`), dim lighting (`暗光`), light background (`白背景`), camera orbit (`环绕`), push-in (`推近`), distant framing (`远景`), and reverse motion (`反转`). Other words are not translated into new geometry.

## Status and license

This project is an early CLI tool. Local smoke video and a diagnostic preview have been rendered and decoded; fresh Blender 4.5.9 setup, denoised preview and a full production render still need clean-environment validation. The hosted workflow is included but its status must be checked on GitHub. License terms are split by component; see [LICENSE.md](LICENSE.md).
