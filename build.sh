#!/bin/sh
set -eu
cd "$(dirname "$0")"
python=${PYTHON:-python3}
"$python" -c 'import sys; sys.exit(0 if sys.version_info[:3] == (3, 14, 6) else "Use Python 3.14.6 (set PYTHON to its executable).")'
"$python" -m venv .venv
.venv/bin/python -m pip --disable-pip-version-check install --no-cache-dir --no-deps \
    'https://files.pythonhosted.org/packages/2c/47/c99d5268f354002ce80f8d029cd9d7d872969da1de8b93d32de4dc56d6f4/fonttools-4.63.0-py3-none-any.whl#sha256=445af2eab030a16b9171ea8bdda7ebf7d96bda2df88ee182a464252f6e05e20d'
.venv/bin/python build.py
