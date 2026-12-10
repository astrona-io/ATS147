#!/usr/bin/env bash
# Reference solution: a Quadlet service with AutoUpdate=registry,
# Notify=healthy, HealthOnFailure=kill and Restart=on-failure; then the
# broken release is pushed and podman auto-update rolls the service back.
set -euo pipefail
lab="ats-147-lab-030-02-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/../bootstrap/helpers.sh"
write_student_file .config/containers/systemd/beacon-147.container <<'UNIT'
[Unit]
Description=Beacon web server

[Container]
ContainerName=beacon-147
Image=localhost:5000/beacon-147:stable
PublishPort=8147:80
AutoUpdate=registry
HealthCmd=wget -q -O /dev/null -T 2 http://127.0.0.1/
HealthInterval=5s
HealthRetries=2
HealthTimeout=3s
HealthOnFailure=kill
Notify=healthy

[Service]
Restart=on-failure

[Install]
WantedBy=default.target
UNIT
as_student systemctl --user daemon-reload
as_student systemctl --user start beacon-147.service
as_student podman build -t localhost:5000/beacon-147:stable "/home/$LAB_USER/beacon-147"
as_student podman push localhost:5000/beacon-147:stable
as_student podman auto-update
wait_as_student 30 podman healthcheck run beacon-147
