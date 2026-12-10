# Auto-Update Rollback And Health Actions

A service that updates itself is only safe if a bad update cannot take it down. A new image can start and still be broken: the process runs, but every request fails. Podman can catch this case. A health check tells systemd when the container really works, a health action ends a container that stops working, and `podman auto-update` goes back to the previous image when the new one fails.

This module joins these three pieces in one Quadlet service. You first let systemd restart a container that turns unhealthy, and then you push a broken image and watch Podman roll the service back.

## What you will learn

After this module, you can:

- choose between the health actions `kill`, `stop` and `restart` for a container that runs in a systemd unit;
- combine `HealthOnFailure=kill` with the systemd setting `Restart=on-failure`;
- make systemd wait for a healthy container with `Notify=healthy`;
- explain how `podman auto-update` finds a failed update and rolls back;
- read the `rolled back` result and find the image the service runs after a rollback.

## How the module is laid out

You start with **Health Actions In A systemd Service**, where a hung web server is ended by Podman and started again by systemd. **Roll Back A Failed Update** then pushes a broken image and shows the rollback, with and without `Notify=healthy`. A graded lab follows right after it.

## Before you start

You should know how to write a Quadlet `.container` file in `~/.config/containers/systemd/`, reload systemd with `systemctl --user daemon-reload` and start the service. You should also know the health check keys `HealthCmd=`, `HealthInterval=` and `HealthRetries=`, and how `AutoUpdate=registry` and `podman auto-update` update a service from an image registry. An image registry is a server that stores images; `podman push` uploads an image to it.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux turned on and Podman 6.1.3 installed. You are logged in as `student`, a normal user with a running systemd user session. The image `docker.io/library/nginx:1.30.8-alpine` is already stored for `student`, and an image registry answers on `localhost:5000` over plain HTTP. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
