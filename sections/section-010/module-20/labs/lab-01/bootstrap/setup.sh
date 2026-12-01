#!/usr/bin/env bash
# Lab: Fedora 45 with the pinned Podman and nginx in the rootless store of
# student. Linger is on while the image is preloaded and off at the end, so
# the learner turns it on.
set -euo pipefail
lab="ats-147-lab-010-02-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/helpers.sh"
install_podman
enable_linger
preload_image "$IMAGE_NGINX"
disable_linger
