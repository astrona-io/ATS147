---
learning_objectives:
- Restart unhealthy services with systemd and roll back failed automatic updates
---
# Playground Guide: Health Actions And Rollback

You work in a shell on a Fedora 45 virtual machine, logged in as `student`. Podman is installed, linger is on, the image `docker.io/library/nginx:1.30.8-alpine` is in your store, and an image registry answers on `localhost:5000`. Keep this shell open while you work through the pages of the module.

## A service that systemd restarts

Put the working image in the registry:

```sh
podman tag docker.io/library/nginx:1.30.8-alpine localhost:5000/beacon:stable
podman push localhost:5000/beacon:stable
```

Save this as `~/.config/containers/systemd/beacon.container`:

```ini
[Unit]
Description=Beacon web server

[Container]
ContainerName=beacon
Image=localhost:5000/beacon:stable
PublishPort=8080:80
AutoUpdate=registry
HealthCmd=wget -q -O /dev/null -T 2 http://127.0.0.1/
HealthInterval=5s
HealthRetries=2
HealthTimeout=3s
HealthOnFailure=kill
Notify=healthy

[Service]
Restart=on-failure

[Install]
WantedBy=default.target
```

Start it:

```sh
systemctl --user daemon-reload
systemctl --user start beacon.service
```

Then make nginx hang and watch systemd start the service again:

```sh
podman exec beacon sh -c 'kill -STOP $(pidof nginx)'
journalctl --user -u beacon.service -f
```

Press Ctrl+C when the journal shows `Started beacon.service`, then run `systemctl --user show beacon.service -p NRestarts`.

## A broken release

Save this as `~/beacon/Containerfile`:

```
FROM docker.io/library/nginx:1.30.8-alpine
LABEL org.opencontainers.image.version=2.0
RUN rm /usr/share/nginx/html/index.html
```

Build it:

```sh
podman build -t localhost:5000/beacon:stable ~/beacon
podman push localhost:5000/beacon:stable
podman auto-update
```

Then check which image the service runs with `podman inspect beacon --format '{{.Image}}'` and `podman image inspect localhost:5000/beacon:stable --format '{{.Id}}'`.

## Common pitfalls

> [!WARNING]
> - Start the service before you build the broken release; the build moves the local tag.
> - `Restart=` belongs in `[Service]`. In `[Container]`, Quadlet writes no unit.
