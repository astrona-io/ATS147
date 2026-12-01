#!/usr/bin/env bash
# Lab: Fedora 45 with the pinned Podman, a systemd user session for
# student, nginx in the rootless store and the running pod bridge-147
# (container web, port 8147). The pod ID is saved for the grader.
set -euo pipefail
lab="ats-147-lab-010-01-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/helpers.sh"
install_podman
enable_linger
preload_image "$IMAGE_NGINX"
as_student podman pod create --name bridge-147 -p 8147:80 >/dev/null
as_student podman run -d --pod bridge-147 --name web "${IMAGE_NGINX%@*}" >/dev/null
wait_as_student 30 curl -fsS http://localhost:8147/
sudo mkdir -p /var/lib/astrona-147
as_student podman pod inspect bridge-147 --format '{{.Id}}' | sudo tee /var/lib/astrona-147/bridge-147.id >/dev/null
