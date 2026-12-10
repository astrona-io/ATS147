#!/usr/bin/env bash
# Lab: Fedora 45 with the pinned Podman, linger on for student, nginx in the
# rootless store and the build folder ~/bridge-147-site with a Containerfile
# and index.html. The base image is preloaded, so the build works offline.
set -euo pipefail
lab="ats-147-lab-020-02-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/helpers.sh"
install_podman
enable_linger
preload_image "$IMAGE_NGINX"
write_student_file bridge-147-site/Containerfile <<'FILE'
FROM docker.io/library/nginx:1.30.8-alpine
COPY index.html /usr/share/nginx/html/index.html
FILE
write_student_file bridge-147-site/index.html <<'FILE'
<h1>bridge-147 status page</h1>
FILE
