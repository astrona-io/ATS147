#!/usr/bin/env bash
# Lab: Fedora 45 with the pinned Podman, linger on and nginx in the rootless
# store of student. It writes a broken Quadlet pair (a misspelled key and a
# Pod= value without the .pod file name) and starts probe-147 by hand on
# port 8147, the port that the pod needs.
set -euo pipefail
lab="ats-147-lab-020-03-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/helpers.sh"
install_podman
enable_linger
preload_image "$IMAGE_NGINX"
write_student_file .config/containers/systemd/starfleet-147.pod <<'UNIT'
[Pod]
PodName=starfleet-147
PublishPort=8147:80
UNIT
write_student_file .config/containers/systemd/beacon-147.container <<'UNIT'
[Unit]
Description=beacon-147 web server

[Container]
ContainerNmae=beacon-147
Image=docker.io/library/nginx:1.30.8-alpine
Pod=starfleet.pod

[Install]
WantedBy=default.target
UNIT
as_student podman rm -f probe-147 >/dev/null 2>&1 || true
as_student podman run -d --name probe-147 -p 8147:80 "${IMAGE_NGINX%@*}" >/dev/null
as_student systemctl --user daemon-reload
