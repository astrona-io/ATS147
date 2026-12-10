# Network And Volume Units

A container that you start with `podman run --network starfleet -v cargo:/data` needs the network `starfleet` and the volume `cargo` to exist first. If they are missing, the start fails. Quadlet solves this with two file types: a `.network` file creates a Podman network and a `.volume` file creates a named volume, each as its own small service. A `.container` file that names them makes systemd create them before the container starts.

## The network file

A Podman network is a virtual network that Podman creates on the host; containers on the same network reach each other by name. The `[Network]` section of a `.network` file holds the same settings as `podman network create`. Save this as `~/.config/containers/systemd/starfleet.network`:

```ini
[Network]
NetworkName=starfleet
Subnet=10.147.0.0/24
Label=app=starfleet
```

`NetworkName` sets the name of the Podman network. Without it, Quadlet calls the network `systemd-starfleet`, so that it never clashes with a network you created by hand. `Subnet` sets the address range, the same as `--subnet`, and `Label` adds a label, the same as `--label`. Other keys follow the same pattern: `Gateway=` is `--gateway`, and `Internal=true` is `--internal`, a network without a route to the outside.

The file name decides the service name. `starfleet.network` becomes `starfleet-network.service`, a one-shot service: it runs one command and is done. Reload systemd and look at that command:

```sh
systemctl --user daemon-reload
systemctl --user cat starfleet-network.service | grep ExecStart
```

```text
ExecStart=/usr/bin/podman network create --ignore --subnet 10.147.0.0/24 --label app=starfleet starfleet
```

The outputs on this page were captured on a Podman 6.1.0 machine with other names, another port and another user, then changed to match this page. `--ignore` tells Podman to do nothing when the network already exists. This has a side effect: if you change `Subnet=` later, the existing network keeps its old subnet. Remove the network with `podman network rm starfleet` and start the service again to apply the change. Stopping the service does not remove the network; the key `NetworkDeleteOnStop=true` changes that.

## The volume file

A named volume is storage that Podman manages and keeps when a container is removed. The `[Volume]` section of a `.volume` file holds the settings of `podman volume create`. Save this as `~/.config/containers/systemd/cargo.volume`:

```ini
[Volume]
VolumeName=cargo
Label=app=starfleet
```

`VolumeName` sets the name of the volume; without it, the volume is called `systemd-cargo`. `Label` adds a label. The file becomes `cargo-volume.service`, which runs `podman volume create --ignore --label app=starfleet cargo`. Like the network, the volume stays when the service stops, and its data stays with it.

## Connect a container

A container uses the network and the volume by naming their Quadlet files. Save this as `~/.config/containers/systemd/bridge.container`:

```ini
[Container]
ContainerName=bridge
Image=docker.io/library/nginx:1.30.8-alpine
Network=starfleet.network
Volume=cargo.volume:/data
PublishPort=8080:80
```

`Network=starfleet.network` and `Volume=cargo.volume:/data` name files, not Podman objects. The generator looks up those files, puts the real names into the `podman run` command, and adds `Requires=` and `After=` lines for their services to `bridge.service`. Start only the container service:

```sh
systemctl --user daemon-reload
systemctl --user start bridge.service
```

Then check the result:

```sh
systemctl --user is-active starfleet-network.service cargo-volume.service bridge.service
podman network inspect starfleet --format '{{.Name}} {{range .Subnets}}{{.Subnet}} {{.Gateway}}{{end}} {{.Labels}}'
podman volume inspect cargo --format '{{.Name}} {{.Labels}}'
```

```text
active
active
active
starfleet 10.147.0.0/24 10.147.0.1 map[app:starfleet]
cargo map[app:starfleet]
```

systemd started the network and volume services first, because `bridge.service` requires them. Both one-shot services stay `active` after their command has finished, because Quadlet sets `RemainAfterExit=yes` for them. Podman picked the first address of the subnet, `10.147.0.1`, as the gateway.

![Diagram: bridge.container names starfleet.network with Network= and cargo.volume with Volume=; systemd starts starfleet-network.service and cargo-volume.service, which run podman network create and podman volume create, before bridge.service runs podman run](images/network-volume-units.svg)

The container now runs on its own network and keeps its data in a named volume, and three files describe all of it. What is still open is where the image comes from: so far it must already be in your store or in a registry.

## Common pitfalls

> [!WARNING]
> - Write `Network=starfleet.network`, not `Network=starfleet`. Only the `.network` file name makes systemd create the network first.
> - Without `NetworkName=` or `VolumeName=`, the objects are called `systemd-starfleet` and `systemd-cargo`.
> - A change to `Subnet=` does not change an existing network. Remove the network, then start the service again.
> - Stopping the services does not remove the network or the volume.
