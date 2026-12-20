#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 MotionLab Cloud contributors
# SPDX-License-Identifier: MIT
set -euo pipefail
cd "$(dirname "$0")"
[[ $(uname -sm) == 'Linux x86_64' ]] || { echo 'Requires Linux x86_64'; exit 1; }
prefix="$HOME/.local/opt"
name=blender-4.5.9-linux-x64
sha=dcdc3eca6c9825bb35a8033b689c053f3cb5a9b0cd2a61b2eac2a49436b4ad3d
mkdir -p "$prefix"
if [[ ! -x "$prefix/$name/blender" ]] || ! command -v ffmpeg >/dev/null || ! command -v ffprobe >/dev/null; then
  mapfile -t deps < packages.txt
  missing=()
  for dep in "${deps[@]}"; do
    if ! dpkg-query -W -f='${Status}' "$dep" 2>/dev/null | grep -q 'install ok installed'; then missing+=("$dep"); fi
  done
  if (( ${#missing[@]} )); then
    if (( EUID != 0 )); then echo "Cloud image needs packages: ${missing[*]}"; exit 1; fi
    apt-get update
    DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends "${missing[@]}"
  fi
fi
if [[ ! -x "$prefix/$name/blender" ]]; then
  tmp=$(mktemp -d "$prefix/.motionlab.XXXXXXXX")
  trap 'rm -rf -- "$tmp"' EXIT
  ok=0
  for host in https://download.blender.org https://mirrors.dotsrc.org/blender https://mirrors.aliyun.com/blender; do
    if curl -fsSL --proto '=https' --proto-redir '=https' --connect-timeout 12 --max-time 220 "$host/release/Blender4.5/$name.tar.xz" -o "$tmp/archive" &&
       echo "$sha  $tmp/archive" | sha256sum -c -; then ok=1; break; fi
  done
  (( ok )) || { echo 'No verified Blender archive'; exit 1; }
  tar -xJf "$tmp/archive" -C "$tmp"
  mv -T "$tmp/$name" "$prefix/$name"
fi
"$prefix/$name/blender" --version
ffmpeg -hide_banner -encoders 2>/dev/null | grep ' libx264 '
ffprobe -version
python3 run.py smoke "setup-$$-$(date +%s)"
