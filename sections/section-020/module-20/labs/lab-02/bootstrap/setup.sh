#!/usr/bin/env bash
# Lab: Fedora 45 with the pinned Podman, linger on for student, nginx in the
# rootless store and the Kubernetes YAML file beacon-147.yaml in the Quadlet
# folder. The learner writes the .kube file.
set -euo pipefail
lab="ats-147-lab-020-02-02"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/helpers.sh"
install_podman
enable_linger
preload_image "$IMAGE_NGINX"
write_student_file .config/containers/systemd/beacon-147.yaml <<'FILE'
apiVersion: v1
kind: Pod
metadata:
  name: beacon-147
spec:
  containers:
  - name: web
    image: docker.io/library/nginx:1.30.8-alpine
    ports:
    - containerPort: 80
FILE
