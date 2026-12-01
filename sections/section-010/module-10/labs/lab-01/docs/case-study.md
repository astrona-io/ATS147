---
learning_objectives:
- Export a pod to Kubernetes YAML and recreate it with podman kube play
---
# Starting Environment

The machine is a Fedora Linux 45 virtual machine with SELinux in enforcing mode and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The pod `bridge-147` runs, with the container `web` from `docker.io/library/nginx:1.30.8-alpine` and host port 8147 published to port 80. The folder `~/kube-147` does not exist yet.
