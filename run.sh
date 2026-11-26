#!/usr/bin/env bash
# Run from any directory. Extra arguments go directly to main.py.
set -euo pipefail
project_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
python_bin="${PYTHON_BIN:-python3}"
if ! command -v "$python_bin" >/dev/null 2>&1; then
    printf '%s\n' 'Python 3 was not found. Install Python or set PYTHON_BIN.' >&2
    exit 1
fi
exec "$python_bin" "$project_dir/main.py" "$@"
