#!/usr/bin/env bash
# Grades the lab inside its VM. Refuses to run anywhere else.
set -euo pipefail
lab="ats-147-lab-020-02-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
lab_directory="$(cd "$(dirname "$0")" && pwd)"
python3 "$lab_directory/testing/check.py" "$@"
