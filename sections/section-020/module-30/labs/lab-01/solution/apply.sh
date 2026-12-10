#!/usr/bin/env bash
# Reference solution: fix the key and the Pod= value in beacon-147.container,
# remove probe-147 to free port 8147, reload systemd and start the service.
set -euo pipefail
lab="ats-147-lab-020-03-01"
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
Pod=starfleet-147.pod

[Install]
WantedBy=default.target
UNIT
as_student podman rm -f probe-147 >/dev/null
as_student systemctl --user daemon-reload
as_student systemctl --user start beacon-147.service
wait_as_student 30 curl -fsS http://localhost:8147/
