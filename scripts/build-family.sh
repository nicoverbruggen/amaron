#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python3 build.py
python3 scripts/build_variants.py "$@"
python3 scripts/generate_specimens.py
for font in out/ttf/*.ttf out/text/*.ttf out/relaxed/*.ttf out/hinted/*.ttf out/kf/*.ttf out/web/*.woff2; do
    if [ -f "$font" ]; then ots-sanitize "$font"; fi
done
set -- out/ttf/*.ttf out/text/*.ttf out/relaxed/*.ttf out/hinted/*.ttf
for font in out/kf/*.ttf; do
    if [ -f "$font" ]; then set -- "$@" "$font"; fi
done
python3 scripts/make_proof_sheet.py --check --fonts "$@"
