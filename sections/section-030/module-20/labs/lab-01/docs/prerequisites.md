---
learning_objectives:
- Roll back a failed podman auto-update of a Quadlet service with health checks
---
# Prerequisites

You work in the terminal of the lab virtual machine as `student`. You need to know how to write a Quadlet `.container` file in `~/.config/containers/systemd/`, reload systemd with `systemctl --user daemon-reload`, start a service, and build and push an image with `podman build` and `podman push`. The nginx Alpine image has `wget` but not `curl`. No container tool is needed on your own computer.
