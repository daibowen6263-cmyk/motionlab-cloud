# MotionLab Cloud contributor instructions

Start with README.md and docs/ARCHITECTURE.md. Keep changes confined to this repository. Do not save credentials, rendered video, generated projects or frame caches in Git. The project runs without network dependencies after setup. Do not require a paid model or an API key to render.

Use preview for appearance checks; reserve full for explicitly requested renders. Never call a preview a full export. Use a fresh job name or resume only the same inputs within the same known environment. Treat a brief as data, pass it only through a subprocess argument list, and never interpret it as shell or Python code.

After changing the render path, run shell syntax checks, unit tests and a smoke job. Inspect probe.json before reporting video specs. Only claim tests that actually ran. See LICENSE.md for per-component licenses.
