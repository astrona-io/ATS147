#!/usr/bin/env bash
# Lab: Fedora 45 with the pinned Podman, a systemd user session for
# student, nginx in the rootless store, the file ~/kube-147/bridge-147.yaml
# (ConfigMap bridge-147-config with the v1 page, PersistentVolumeClaim
# bridge-147-data and the pod bridge-147 on port 8147), played once. A random
# token is written to /data/token.txt in the volume; the token and the pod ID
# are saved for the grader.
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
write_student_file kube-147/bridge-147.yaml <<'YAML'
apiVersion: v1
kind: ConfigMap
metadata:
  name: bridge-147-config
data:
  index.html: |
    <h1>bridge-147 v1</h1>
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: bridge-147-data
spec:
  accessModes:
  - ReadWriteOnce
  resources:
    requests:
      storage: 1Gi
---
apiVersion: v1
kind: Pod
metadata:
  name: bridge-147
spec:
  containers:
  - name: web
    image: docker.io/library/nginx:1.30.8-alpine
    ports:
    - containerPort: 80
      hostPort: 8147
    volumeMounts:
    - name: site
      mountPath: /usr/share/nginx/html
    - name: data
      mountPath: /data
  volumes:
  - name: site
    configMap:
      name: bridge-147-config
  - name: data
    persistentVolumeClaim:
      claimName: bridge-147-data
YAML
as_student podman kube play /home/student/kube-147/bridge-147.yaml >/dev/null
wait_as_student 30 curl -fsS http://localhost:8147/
data_token="$(od -An -N8 -tx1 /dev/urandom | tr -d ' \n')"
as_student podman exec bridge-147-web sh -c "printf '%s\n' '$data_token' > /data/token.txt"
sudo mkdir -p /var/lib/astrona-147
printf '%s\n' "$data_token" | sudo tee /var/lib/astrona-147/bridge-147-data.token >/dev/null
as_student podman pod inspect bridge-147 --format '{{.Id}}' | sudo tee /var/lib/astrona-147/bridge-147.id >/dev/null
