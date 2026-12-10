---
learning_objectives:
- Run networks, volumes, built images and Kubernetes YAML as Quadlet user services
---
# Playground Guide: More Quadlet Unit Types

You work in a shell on a Fedora 45 virtual machine, logged in as `student`. Podman is installed, linger is on and the images `docker.io/library/nginx:1.30.8-alpine` and `docker.io/library/busybox:1.37.0` are in your store. Keep this shell open while you work through the pages of the module.

## A network, a volume and a built image

Create the folder `~/bridge-site` with an `index.html` that holds `<h1>bridge status page</h1>`, and save this as `~/bridge-site/Containerfile`:

```text
FROM docker.io/library/nginx:1.30.8-alpine
COPY index.html /usr/share/nginx/html/index.html
```

Save this as `~/.config/containers/systemd/starfleet.network`:

```ini
[Network]
NetworkName=starfleet
Subnet=10.147.0.0/24
```

Save this as `~/.config/containers/systemd/cargo.volume`:

```ini
[Volume]
VolumeName=cargo
```

Save this as `~/.config/containers/systemd/bridge.build`:

```ini
[Build]
ImageTag=localhost/bridge:1.0
File=/home/student/bridge-site/Containerfile
SetWorkingDirectory=file
```

Save this as `~/.config/containers/systemd/bridge.container`:

```ini
[Container]
ContainerName=bridge
Image=bridge.build
Network=starfleet.network
Volume=cargo.volume:/data
PublishPort=8080:80
```

Start it:

```sh
systemctl --user daemon-reload
systemctl --user start bridge.service
```

Then check the result:

```sh
podman quadlet list
podman network inspect starfleet --format '{{range .Subnets}}{{.Subnet}}{{end}}'
curl -s http://localhost:8080/
```

## A second container on the same network

Save this as `~/.config/containers/systemd/probe.container`, a busybox container that only sleeps:

```ini
[Container]
ContainerName=probe
Image=docker.io/library/busybox:1.37.0
Network=starfleet.network
Exec=sleep infinity
```

Start it:

```sh
systemctl --user daemon-reload
systemctl --user start probe.service
```

Then check the result. Containers on the same Podman network reach each other by name:

```sh
podman exec probe wget -qO- http://bridge/
```

## A pod from Kubernetes YAML

Save a pod definition named `beacon` with one nginx container as `~/.config/containers/systemd/beacon.yaml`, and save this as `~/.config/containers/systemd/beacon.kube`:

```ini
[Kube]
Yaml=beacon.yaml
PublishPort=8081:80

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
podman pod ps
curl -s http://localhost:8081/ | grep title
/usr/libexec/podman/quadlet -dryrun -user | grep 'kube play'
```

## Common pitfalls

> [!WARNING]
> - Name the Quadlet file (`starfleet.network`, `bridge.build`), not the Podman object, or systemd does not start the objects first.
> - Unit files have no `~`; write `/home/student/...` in `File=`.
> - Run `systemctl --user daemon-reload` after every change to a Quadlet file.
