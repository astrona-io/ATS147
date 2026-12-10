---
learning_objectives:
- Find why a Quadlet unit was not generated or does not start, and fix it
---
# Starting Environment

The machine is a Fedora Linux 45 virtual machine with SELinux in enforcing mode and Podman 6.1.3 installed. You are logged in as `student`, a normal user whose systemd user session runs without a login (linger is on). The image `docker.io/library/nginx:1.30.8-alpine` is in the container store of `student`. The folder `~/.config/containers/systemd` holds `beacon-147.container` and `starfleet-147.pod`, and some containers already run.
