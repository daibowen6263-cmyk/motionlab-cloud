# Installation

Supported target: Linux x86-64 with Blender 4.5.9 LTS, Python ≥3.9 for the host runner, and FFmpeg/FFprobe on PATH. Render mode requires a build with the libx264 video encoder. The preset expects Cycles CPU and OpenImageDenoise for preview/full. Dependencies are installed separately rather than vendored. Render jobs need no network once dependencies are installed.

## Disposable Debian/Ubuntu environment

Review `packages.txt` and install those OS packages using your normal administrator process. Then run `bash setup.sh`. It installs the pinned native Blender archive into `~/.local/opt`, checks its SHA-256 before unpacking and runs a three-frame smoke render. It may install missing OS packages only when invoked as root; do not use an elevated personal shell for the project. Budget free disk for Blender, frame caches and output.

## Codex cloud workspace

In a compatible Linux x86-64 workspace with uv, install via `bash cloud.sh`. The script provisions Python 3.11 and PyPI `bpy==4.5.9` under the user home, builds a headless launcher and calls the same smoke check. This mode does not provide the graphical editor. The Python 3.11 requirement applies to that wheel, not to `run.py`. If you encounter network restrictions or missing privileges, check the setup log rather than supplying credentials or disabling verification.

## Existing Blender

Set `BLENDER` to the absolute path to a compatible Blender executable and run `python3 run.py smoke check`. To avoid reusing cached frames, choose a new job name for each clean check. Expect `144 256 3 3` and inspect `renders/check/probe.json`; a smoke result does not validate preview/full or all systems. Other Blender versions and operating systems should not be advertised as supported merely because an individual smoke test passes.

## Preview-only diagnostic fallback

If an otherwise compatible existing Blender was compiled without OpenImageDenoise, `MOTIONLAB_PREVIEW_ALLOW_NO_OIDN=1` lets an operator opt into a diagnostic preview without denoising. Use a fresh job name; the opt-in is recorded in the job metadata. This does not change smoke or full behavior and is not a substitute for validating the supported 4.5.9 pipeline.
