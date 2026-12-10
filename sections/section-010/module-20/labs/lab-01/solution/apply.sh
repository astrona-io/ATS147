#!/usr/bin/env bash
# Reference solution, in the order of solution.md: add the Secret
# bridge-147-secret and DB_PASSWORD to bridge-147.yaml and replace the pod,
# then change the page to v2 and replace the pod again. Both replacements use
# podman kube play --replace, so the volume bridge-147-data stays.
set -euo pipefail
lab="ats-147-lab-010-02-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/../bootstrap/helpers.sh"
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
kind: Secret
metadata:
  name: bridge-147-secret
data:
  password: Y2FyZ28tMTQ3LXBhc3M=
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
    env:
    - name: DB_PASSWORD
      valueFrom:
        secretKeyRef:
          name: bridge-147-secret
          key: password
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
as_student podman kube play --replace /home/student/kube-147/bridge-147.yaml
wait_as_student 30 sh -c 'podman exec bridge-147-web printenv DB_PASSWORD | grep -qx cargo-147-pass'
write_student_file kube-147/bridge-147.yaml <<'YAML'
apiVersion: v1
kind: ConfigMap
metadata:
  name: bridge-147-config
data:
  index.html: |
    <h1>bridge-147 v2</h1>
---
apiVersion: v1
kind: Secret
metadata:
  name: bridge-147-secret
data:
  password: Y2FyZ28tMTQ3LXBhc3M=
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
    env:
    - name: DB_PASSWORD
      valueFrom:
        secretKeyRef:
          name: bridge-147-secret
          key: password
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
as_student podman kube play --replace /home/student/kube-147/bridge-147.yaml
wait_as_student 30 sh -c 'curl -fsS http://localhost:8147/ | grep -q "bridge-147 v2"'
