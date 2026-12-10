---
learning_objectives:
- Find why a Quadlet unit was not generated or does not start, and fix it
---
# Playground Guide: Debug Quadlet

You work in a shell on a Fedora 45 virtual machine, logged in as `student`. Podman is installed, linger is on and the image `docker.io/library/nginx:1.30.8-alpine` is in your store. Keep this shell open while you work through the pages of the module.

## A file that the generator rejects

Create the Quadlet folder:

```sh
mkdir -p ~/.config/containers/systemd
```

Save this as `~/.config/containers/systemd/beacon.container`. The key `PublishPorts` is wrong on purpose:

```ini
[Unit]
Description=beacon web server

[Container]
ContainerName=beacon
Image=docker.io/library/nginx:1.30.8-alpine
PublishPorts=8080:80
```

Reload systemd and try to start the service:

```sh
systemctl --user daemon-reload
systemctl --user start beacon.service
```

Then find the error:

```sh
podman quadlet list
/usr/lib/systemd/system-generators/podman-system-generator --user --dryrun
systemd-analyze --user --generators=true verify beacon.service
journalctl --user -b -g quadlet-generator
```

Change the key to `PublishPort`, reload systemd and run `systemd-analyze` again until it prints nothing.

## A service that fails to start

Take the port with a container that you start by hand, then start the service:

```sh
podman run -d --name probe -p 8080:80 docker.io/library/nginx:1.30.8-alpine
systemctl --user start beacon.service
```

Then read the state and the log:

```sh
systemctl --user status beacon.service --no-pager
journalctl --user -xeu beacon.service --no-pager
```

Remove `probe`, start `beacon.service` again and check it with `systemctl --user is-active beacon.service`.

## Common pitfalls

> [!WARNING]
> - `systemctl --user daemon-reload` does not print generator errors.
> - After "Start request repeated too quickly", run `systemctl --user reset-failed <unit>`.
