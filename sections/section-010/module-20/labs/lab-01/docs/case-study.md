---
learning_objectives:
- Run a container as a Quadlet user service that starts at boot
---
# Starting Environment

The machine is a Fedora Linux 45 virtual machine with SELinux in enforcing mode and Podman 6.1.3 installed. You are logged in as `student`, a normal user who may use `sudo`. The image `docker.io/library/nginx:1.30.8-alpine` is in the container store of `student`. Linger is off for `student`, and the folder `~/.config/containers/systemd` does not exist yet.
