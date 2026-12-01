#!/usr/bin/env bash
# Reference solution: a Quadlet file for beacon-147 with WantedBy=default.target,
# linger for student, a daemon-reload and a start of the user service.
set -euo pipefail
lab="ats-147-lab-010-02-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/../bootstrap/helpers.sh"
write_student_file .config/containers/systemd/beacon-147.container <<'UNIT'
[Unit]
Description=beacon-147 web server

[Container]
ContainerName=beacon-147
Image=docker.io/library/nginx:1.30.8-alpine
PublishPort=8147:80

[Install]
WantedBy=default.target
UNIT
enable_linger
as_student systemctl --user daemon-reload
as_student systemctl --user start beacon-147.service
wait_as_student 30 curl -fsS http://localhost:8147/
