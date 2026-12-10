---
learning_objectives:
- Add a Secret to a Kubernetes YAML file and roll out a ConfigMap change with podman kube play --replace
---
# Starting Environment

The machine is a Fedora Linux 45 virtual machine with SELinux in enforcing mode and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The file `~/kube-147/bridge-147.yaml` holds the ConfigMap `bridge-147-config` with the page `<h1>bridge-147 v1</h1>`, the PersistentVolumeClaim `bridge-147-data` and the pod `bridge-147`. The pod runs from that file: its container `bridge-147-web` uses `docker.io/library/nginx:1.30.8-alpine`, serves the page on host port 8147 and mounts the volume `bridge-147-data` at `/data`, where the file `token.txt` already exists. No Podman secret exists yet.
