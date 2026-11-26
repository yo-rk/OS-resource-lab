#!/usr/bin/env bash
# Validate the implementation, then execute all four bundled workloads.
set -euo pipefail
project_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
python_bin="${PYTHON_BIN:-python3}"
cd "$project_dir"
"$python_bin" -m unittest discover -s tests -v
for workload in "$project_dir"/samples/*.json; do
    printf '\nRunning %s\n' "$(basename "$workload")"
    "$python_bin" "$project_dir/main.py" --input "$workload" --output "$project_dir/outputs"
done
