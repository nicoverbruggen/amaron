# Agent Instructions

- Do not edit `CHANGELOG.md` or create new Python scripts unless explicitly requested. If either is needed, ask first.
- Use the bundled Bitter variable fonts in `src/` and edit the transformations in `build.py`.
- Preserve the bundled sources and upstream license.
- Use the `fntbld-oci` container for build-related tasks instead of native host tooling. This container has access to Python with `fonttools`, and also FontForge.
- Always validate that the build script works correctly when applying changes.
- Preferred command from the repository root: `./local-build.sh`
- When creating a new release, bump `VERSION` in the repository's root first.
- Before tagging a new release, update the specimen layout or sample text, change [scripts/generate_specimens.py](./scripts/generate_specimens.py).
