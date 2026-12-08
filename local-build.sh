#!/bin/sh
set -eu
case "${1:-}" in
  --help|-h) echo "Usage: ./local-build.sh [--without-kobofix] [--without-crosspoint] [--without-web]"; exit ;;
esac
image="ghcr.io/nicoverbruggen/fntbld-oci@sha256:e17bde151d7da793aee02badfdc3973b4e6ec9d61c7baf9f1287b8fe2b89c521"
cd "$(dirname "$0")"
if command -v podman >/dev/null; then
    runtime=podman
    volume="$PWD:/work:z"
else
    runtime=docker
    volume="$PWD:/work"
fi
exec "$runtime" run --rm -v "$volume" -w /work -e PYTHONDONTWRITEBYTECODE=1 \
    "$image" ./scripts/build-family.sh "$@"
