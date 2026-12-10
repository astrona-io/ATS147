---
learning_objectives:
- Roll back a failed podman auto-update of a Quadlet service with health checks
---
# Starting Environment

The machine is a Fedora Linux 45 virtual machine with SELinux in enforcing mode and Podman 6.1.3 installed. You are logged in as `student`, a normal user with a running systemd user session that linger keeps alive. The image `docker.io/library/nginx:1.30.8-alpine` is in the container store of `student`, and an image registry answers on `localhost:5000` over plain HTTP. The registry holds that nginx image as `localhost:5000/beacon-147:stable`. The folder `~/beacon-147` holds the `Containerfile` of the next release. `~/.config/containers/systemd/` exists and is empty, and no container runs yet.
