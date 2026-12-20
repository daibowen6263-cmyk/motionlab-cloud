# Contributing

Work in an isolated branch or checkout. Confirm asset and code ownership before adding files. Never commit credentials, model account identifiers, generated Blender files, PNG frame caches or exported movies.

Keep behavior changes small and include an explanation of the user's observable result. Run `bash -n setup.sh cloud.sh` and `python3 -m unittest discover -s tests -v`. For pipeline or scene changes run `python3 run.py smoke <fresh-name>` and retain the FFprobe profile. For appearance changes run a fresh preview and inspect at least a representative frame as well as the metadata. Document the exact Blender and FFmpeg versions and distinguish actual runs from planned checks.

Request maintainer review before changing presets, worker trust boundaries, system installation or licensing. Do not send a real private asset or credential in a vulnerability report. Only submit inputs that you are authorized to contribute under the component license documented in LICENSE.md.
