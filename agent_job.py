# SPDX-FileCopyrightText: 2026 MotionLab Cloud contributors
# SPDX-License-Identifier: MIT
"""Version 1 model-neutral, local-only job adapter for run.py."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
MODES = ("smoke", "preview", "full", "build")
MAX_INPUT = 8192


def _unique_fields(pairs):
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError(f"Duplicate field: {key}")
        fields[key] = value
    return fields


def load_job(stream):
    raw = stream.read(MAX_INPUT + 1)
    if len(raw) > MAX_INPUT:
        raise ValueError("Job exceeds 8192 bytes")
    job = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_fields)
    if not isinstance(job, dict) or set(job) != {"version", "mode", "name", "brief"}:
        raise ValueError("Expected version, mode, name and brief only")
    if type(job["version"]) is not int or job["version"] != 1:
        raise ValueError("Unsupported job version")
    if job["mode"] not in MODES:
        raise ValueError("Unknown mode")
    name, brief = job["name"], job["brief"]
    if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", name):
        raise ValueError("Invalid name")
    if not isinstance(brief, str) or not brief.strip() or len(brief) > 1000:
        raise ValueError("Expected a nonempty brief of at most 1000 characters")
    if any(ord(c) < 32 or 0xD800 <= ord(c) <= 0xDFFF for c in brief):
        raise ValueError("Brief cannot contain control characters or invalid Unicode")
    return job


def execute(job, allow_full=False, root=ROOT):
    if job["mode"] == "full" and not allow_full:
        raise ValueError("Full mode requires operator opt-in: --allow-full")
    renders = root / "renders"
    dest = renders / job["name"]
    for path in (renders, dest):
        if path.is_symlink() or path.resolve() != path.absolute():
            raise ValueError("Managed output paths cannot be redirected")
    renders.mkdir(exist_ok=True)
    try:
        dest.mkdir()
    except FileExistsError as error:
        raise ValueError("Agent jobs require a fresh name; use run.py to resume.") from error
    command = [sys.executable, str(root / "run.py"), job["mode"], job["name"],
               "--", job["brief"]]
    result = subprocess.run(command, cwd=root, stdout=sys.stderr, check=False)
    files = ["job.json", "Orbit.blend"]
    if job["mode"] != "build":
        files += ["Orbit.mp4", "probe.json", "times.csv"]
    if result.returncode or any(not (dest / path).is_file() for path in files):
        raise RuntimeError(f"Render failed or incomplete (exit {result.returncode})")
    return {"version": 1, "status": "ok", "mode": job["mode"],
            "name": job["name"], "files": {p: (dest / p).relative_to(root).as_posix()
                                         for p in files}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", help="UTF-8 JSON file or - for stdin")
    parser.add_argument("--allow-full", action="store_true",
                        help="operator permission for the expensive full mode")
    args = parser.parse_args()
    try:
        if args.job == "-":
            job = load_job(sys.stdin.buffer)
        else:
            with open(args.job, "rb") as handle:
                job = load_job(handle)
        print(json.dumps(execute(job, args.allow_full), ensure_ascii=False))
        return 0
    except (OSError, ValueError, RuntimeError) as error:
        print(json.dumps({"version": 1, "status": "error", "message": str(error)},
                         ensure_ascii=True))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
