#!/usr/bin/env bash
# Lab: Fedora 45 with the pinned Podman, nginx in the rootless store of
# student and linger on, so the systemd timers of the health check run
# without a login.
set -euo pipefail
lab="ats-147-lab-010-03-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/helpers.sh"
install_podman
enable_linger
preload_image "$IMAGE_NGINX"
