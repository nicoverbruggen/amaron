#!/bin/sh
# Prepare local release archives and optional notes comparing two builds.
set -eu
image="ghcr.io/nicoverbruggen/fntbld-oci@sha256:e17bde151d7da793aee02badfdc3973b4e6ec9d61c7baf9f1287b8fe2b89c521"
cd "$(dirname "$0")/.."
if [ "$#" -gt 1 ]; then echo "Usage: scripts/release.sh [previous-ttf-directory]" >&2; exit 2; fi
./local-build.sh
runtime=docker
if command -v podman >/dev/null; then runtime=podman; fi
"$runtime" run --rm -v "$PWD:/work" -w /work "$image" python3 scripts/package_release.py
if [ "$#" -eq 1 ]; then
    "$runtime" run --rm -v "$PWD:/work" -v "$(cd "$1" && pwd):/baseline:ro" -w /work \
        "$image" python3 scripts/font_diff.py /baseline out/ttf \
        --family Amaron --summary --title "v$(cat VERSION)" -o out/release/changes.md
fi
