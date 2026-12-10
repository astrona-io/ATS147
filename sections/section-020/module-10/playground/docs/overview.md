---
learning_objectives:
- Run containers, pods and volumes as Quadlet user services that start at boot
---
# Playground Guide: Quadlet And systemd

You work in a shell on a Fedora 45 virtual machine, logged in as `student`. Podman is installed, linger is on and the image `docker.io/library/nginx:1.30.8-alpine` is in your store. Keep this shell open while you work through the pages of the module.

## A container service

Save this as `~/.config/containers/systemd/beacon.container`:

```ini
[Unit]
Description=beacon web server

[Container]
ContainerName=beacon
Image=docker.io/library/nginx:1.30.8-alpine
PublishPort=8080:80

[Install]
WantedBy=default.target
```

Start it:

```sh
systemctl --user daemon-reload
systemctl --user start beacon.service
```

Then check the result:

```sh
systemctl --user status beacon.service --no-pager
systemctl --user is-enabled beacon.service
loginctl show-user student -p Linger
podman quadlet list
curl -s http://localhost:8080 | grep title
```

## A pod and a volume

Remove the first service, then write `cargo.volume` with only `[Volume]`, `starfleet.pod` with `[Pod]`, `PodName=starfleet` and `PublishPort=8080:80`, and `bridge.container` with `Pod=starfleet.pod` and `Volume=cargo.volume:/usr/share/nginx/html`:

```sh
podman quadlet rm --force beacon.container
systemctl --user daemon-reload
systemctl --user start bridge.service
podman pod ps
podman volume ls
```

## Common pitfalls

> [!WARNING]
> - Run `systemctl --user daemon-reload` after every change to a Quadlet file.
> - `systemctl --user enable` fails on Quadlet units; use `WantedBy=` instead.
