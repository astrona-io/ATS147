# Pods And Volumes

One container is rarely the whole application. A web server needs its files, and those files must survive when the service creates a fresh container on every start. Quadlet has a file type for each Podman object: `.pod` for a pod and `.volume` for a named volume. A `.container` file can point at both, and Quadlet then starts them in the right order.

## Three files

A named volume is storage that Podman manages and keeps when a container is removed. Save this as `~/.config/containers/systemd/cargo.volume`:

```ini
[Volume]
```

An empty `[Volume]` section is enough. Quadlet creates a volume named `systemd-cargo`; the key `VolumeName=` sets another name.

A pod is a group of containers that share one network namespace. Save this as `~/.config/containers/systemd/starfleet.pod`:

```ini
[Pod]
PodName=starfleet
PublishPort=8080:80
```

`PodName` sets the pod name; without it, the pod is called `systemd-starfleet`. The port belongs to the pod, because all its containers share the same network.

Last, the container joins the pod and mounts the volume. Save this as `~/.config/containers/systemd/bridge.container`:

```ini
[Container]
ContainerName=bridge
Image=docker.io/library/nginx:1.30.8-alpine
Pod=starfleet.pod
Volume=cargo.volume:/usr/share/nginx/html

[Install]
WantedBy=default.target
```

`Pod=starfleet.pod` and `Volume=cargo.volume:...` name the other Quadlet files, not the Podman objects. Quadlet looks up those files and uses the names they create.

## Start them

Reload systemd and list the files:

```sh
systemctl --user daemon-reload
podman quadlet list
```

```text
NAME                UNIT NAME              PATH ON DISK                                                STATUS         APPLICATION  POD
bridge.container    bridge.service         /home/student/.config/containers/systemd/bridge.container   inactive/dead               starfleet.pod
cargo.volume        cargo-volume.service   /home/student/.config/containers/systemd/cargo.volume       inactive/dead
starfleet.pod       starfleet-pod.service  /home/student/.config/containers/systemd/starfleet.pod      inactive/dead
```

The outputs on this page were captured with other names and another user, then changed to match this page. The unit names differ by type: a `.pod` file becomes `<name>-pod.service` and a `.volume` file becomes `<name>-volume.service`. Start only the container service:

```sh
systemctl --user start bridge.service
```

Then check the result:

```sh
systemctl --user is-active starfleet-pod.service cargo-volume.service bridge.service
podman volume ls --format '{{.Name}}'
curl -s http://localhost:8080 | grep title
```

```text
active
active
active
systemd-cargo
<title>Welcome to nginx!</title>
```

systemd started all three services. The generator added the order to the `bridge.service` unit: it requires `cargo-volume.service` and is bound to `starfleet-pod.service`, so the volume and the pod exist before the container starts. The page still answers, because Podman copies the files from the image into an empty named volume the first time a container mounts it.

![Diagram: bridge.container points at starfleet.pod and cargo.volume; systemd starts cargo-volume.service and starfleet-pod.service before bridge.service](images/quadlet-pod-volume.svg)

## Stop and remove

Stopping `starfleet-pod.service` stops the pod and every container in it. To remove the files, give all three to `podman quadlet rm`:

```sh
systemctl --user stop starfleet-pod.service
podman quadlet rm bridge.container starfleet.pod cargo.volume
```

The volume `systemd-cargo` stays, with its data, until you remove it with `podman volume rm systemd-cargo`.

You can now describe a container, its pod and its storage in three short files and let systemd start them in order. What is still open is how the service notices when the container inside it stops working.

## Common pitfalls

> [!WARNING]
> - Write `Pod=starfleet.pod`, not `Pod=starfleet`. The value names the Quadlet file.
> - The volume is called `systemd-cargo`, not `cargo`, unless you set `VolumeName=`.
> - Publish ports in the `.pod` file. A container in a pod cannot publish its own ports.
> - `podman quadlet rm` keeps the volume and its data.
