# Health Checks And Auto-Update

A container can run and still be broken. The web server process exists, so `podman ps` says `Up`, but it no longer answers requests. A service also gets old: a new image with a fix arrives in the registry, and the running container keeps the old one. Podman can watch for both problems. A health check runs a command inside the container to test it, and `podman auto-update` replaces a service's container when its image changes.

This module adds a health check that restarts a broken container, and then updates a Quadlet service to a new image from a registry.

## What you will learn

After this module, you can:

- add a health check with `--health-cmd`, `--health-interval`, `--health-retries` and `--health-timeout`;
- choose what Podman does when a container turns unhealthy with `--health-on-failure`;
- run a health check by hand with `podman healthcheck run` and read the health state;
- mark a service for updates with `AutoUpdate=registry` or the label `io.containers.autoupdate`;
- check for and apply updates with `podman auto-update --dry-run` and `podman auto-update`;
- explain the rollback and the `podman-auto-update.timer`.

## How the module is laid out

You start with **Health Checks**, where a web server hangs and Podman restarts it. A graded lab follows right after it. **Automatic Updates** then pushes a new image to a registry and lets Podman update a running service.

## Before you start

You should know how to run a container with `podman run`, publish a port and run a command in a container with `podman exec`. You should also know how to write a Quadlet `.container` file in `~/.config/containers/systemd/`, reload systemd with `systemctl --user daemon-reload` and start the service. An image registry is a server that stores images; `podman push` uploads an image to it and `podman pull` downloads one.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux turned on and Podman 6.1.3 installed. You are logged in as `student`, a normal user with a running systemd user session. The image `docker.io/library/nginx:1.30.8-alpine` is already stored for `student`, and an image registry answers on `localhost:5000` over plain HTTP. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
