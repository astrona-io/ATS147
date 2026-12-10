---
learning_objectives:
- Run a Kubernetes YAML file as a Quadlet user service with a .kube file
---
# Starting Environment

The machine is a Fedora Linux 45 virtual machine with SELinux in enforcing mode and Podman 6.1.3 installed. You are logged in as `student`, a normal user. Linger is on for `student`, and the image `docker.io/library/nginx:1.30.8-alpine` is in the container store of `student`. The file `~/.config/containers/systemd/beacon-147.yaml` describes the pod `beacon-147` with one nginx container called `web` and publishes no host port.
