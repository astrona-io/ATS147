#!/usr/bin/env bash
# Lab: Fedora 45 with the pinned Podman, linger on, nginx in the rootless
# store of student and the lab registry on localhost:5000. The working image
# is pushed as localhost:5000/beacon-147:stable, and the Containerfile of the
# broken release (no index.html, so the health check gets 403) waits in
# ~/beacon-147.
set -euo pipefail
lab="ats-147-lab-030-02-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/helpers.sh"
install_podman
enable_linger
preload_image "$IMAGE_NGINX"
start_lab_registry
as_student podman tag docker.io/library/nginx:1.30.8-alpine localhost:5000/beacon-147:stable
wait_as_student 15 podman push localhost:5000/beacon-147:stable
write_student_file beacon-147/Containerfile <<'CONTAINERFILE'
FROM docker.io/library/nginx:1.30.8-alpine
LABEL org.opencontainers.image.version=2.0
RUN rm /usr/share/nginx/html/index.html
CONTAINERFILE
as_student mkdir -p "/home/$LAB_USER/.config/containers/systemd"
