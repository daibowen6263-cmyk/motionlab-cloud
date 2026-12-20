# Architecture

- `run.py` is the user-facing Python CLI. It creates one repository-relative job directory and records mode, brief and the scene script hash. It starts Blender as a subprocess with fixed orchestration arguments. It encodes numbered PNGs with FFmpeg and verifies the output profile with FFprobe before replacing `Orbit.mp4`.
- `orbit.py` runs in Blender. It creates a procedural animation, stages an editable 1080×1920, 30 fps scene, then renders stills at the selected sampling factor. The scene is constructed from Blender primitives; no source artwork is fetched as part of rendering.
- `setup.sh` prepares the native Linux toolchain; `cloud.sh` provides a pinned bpy-based alternative for compatible headless workspaces.
- `agent_job.py` is an optional, versioned JSON adapter over the same CLI, with no network runtime.
- `.github/workflows/ci.yml` defines shell syntax / Python tests on push and pull request, and a manually dispatched smoke render. Hosted runs are not implied by the workflow file.

Jobs use a named directory for continuity. The script hash does not pin the executable or environment, so never share a frame cache between Blender versions, host configurations or simultaneous jobs. A future isolated worker should add per-job process time, memory, storage and concurrency limits, executable provenance, structured errors and cache-version keys. This repository must not be exposed to untrusted users as a service without a separate isolation design.
