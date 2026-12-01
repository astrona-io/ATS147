#!/usr/bin/env bash
# Reference solution: export bridge-147 to YAML, remove it and play the file.
set -euo pipefail
lab="ats-147-lab-010-01-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/../bootstrap/helpers.sh"
as_student mkdir -p /home/student/kube-147
as_student podman kube generate bridge-147 -f /home/student/kube-147/bridge-147.yaml
as_student podman pod rm -f bridge-147
as_student podman kube play /home/student/kube-147/bridge-147.yaml
