#!/usr/bin/env bash
# Reference solution: a .kube file for beacon-147.yaml with PublishPort,
# AutoUpdate and WantedBy=default.target, then a daemon-reload and a start.
set -euo pipefail
lab="ats-147-lab-020-02-02"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/../bootstrap/helpers.sh"
write_student_file .config/containers/systemd/beacon-147.kube <<'UNIT'
[Unit]
Description=beacon-147 pod from Kubernetes YAML

[Kube]
Yaml=beacon-147.yaml
PublishPort=8147:80
AutoUpdate=registry

[Install]
WantedBy=default.target
UNIT
as_student systemctl --user daemon-reload
as_student systemctl --user start beacon-147.service
wait_as_student 60 curl -fsS http://localhost:8147/
