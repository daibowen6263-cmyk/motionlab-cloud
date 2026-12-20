#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 MotionLab Cloud contributors
# SPDX-License-Identifier: GPL-3.0-only
set -eu
cd "$(dirname "$0")"
base="$HOME/.local/opt"
venv="$base/bpy459"
if ! "$venv/bin/python" -c 'import sys,bpy; assert sys.version_info[:2]==(3,11) and bpy.app.version==(4,5,9)' 2>/dev/null; then
uv python install 3.11
if [ ! -x "$venv/bin/python" ]; then uv venv --python 3.11 "$venv"; fi
uv pip install --python "$venv/bin/python" --index-url https://pypi.org/simple 'bpy==4.5.9'
fi
dir="$base/blender-4.5.9-linux-x64"
mkdir -p "$dir"
if [ ! -e "$dir/blender" ] || grep -q '^# MotionLab bpy launcher$' "$dir/blender"; then
{
printf '#!%s/bin/python\n' "$venv"
cat <<'PY'
# MotionLab bpy launcher
import sys, runpy, bpy
if bpy.app.version != (4,5,9):
    raise SystemExit("Expected Blender 4.5.9")
args=sys.argv[1:]
if args in (["--version"],["-v"]):
    print("Blender",bpy.app.version_string,"(PyPI bpy)")
    sys.exit()
code=1
while args:
    opt=args.pop(0)
    if opt in ("-b","--background"): continue
    if opt=="--factory-startup": bpy.ops.wm.read_factory_settings()
    elif opt=="--python-exit-code": code=int(args.pop(0))
    elif opt=="--": break
    elif opt in ("-P","--python","--python-expr"):
        value=args.pop(0)
        try:
            if opt=="--python-expr": exec(value,{"__name__":"__main__"})
            else: runpy.run_path(value,run_name="__main__")
        except Exception:
            import traceback
            traceback.print_exc()
            sys.exit(code or 1)
    else: raise SystemExit("Unsupported bpy option: "+opt)
PY
} > "$dir/blender"
chmod +x "$dir/blender"
fi
bash setup.sh
