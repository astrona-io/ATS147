# Rootful System Services

Every Quadlet file so far belonged to `student` and ran under that user's own systemd instance. That is the right default: a rootless container runs with the rights of a normal user, so a mistake in it cannot change the whole machine. Some services still need root. This page shows when that is, where the files of a root service go, and what changes when the system instance of systemd runs it.

## When a service needs root

A rootful container is a container that root starts. It runs with the rights of root on the host, so use it only when a rootless container cannot do the job. The most common case is a port below 1024. On Fedora the kernel setting `net.ipv4.ip_unprivileged_port_start` is 1024, so a normal user cannot open ports 1 to 1023:

```sh
sysctl net.ipv4.ip_unprivileged_port_start
```

```text
net.ipv4.ip_unprivileged_port_start = 1024
```

A web server that must answer on port 80 is a typical example. A second case is a service that belongs to the machine and not to a person: it should start at boot with the system and should not depend on a user account and its linger setting. Everything else stays rootless.

## Where the files go

Root has its own Quadlet folders, which the generator of the system instance reads. The system instance is the systemd that runs as process 1 and starts the services of the whole machine. Quadlet reads root's files from three folders:

- `/etc/containers/systemd/` for files that an administrator writes;
- `/run/containers/systemd/` for temporary files that are gone after a reboot;
- `/usr/share/containers/systemd/` for files that a package installs.

A file in `/run` wins over a file with the same name in `/etc`, and `/etc` wins over `/usr`. Your own files go in `/etc/containers/systemd/`. The folder belongs to root, so create it with `sudo`:

```sh
sudo mkdir -p /etc/containers/systemd
```

Open the editor with `sudo` too, for example `sudo nano /etc/containers/systemd/beacon.container`. Save this as `/etc/containers/systemd/beacon.container`:

```ini
[Unit]
Description=beacon web server on port 80

[Container]
ContainerName=beacon
Image=docker.io/library/nginx:1.30.8-alpine
PublishPort=80:80

[Install]
WantedBy=multi-user.target
```

The `[Container]` section is the same as in a user file. The `[Install]` section is different. `multi-user.target` is the target that the system instance reaches on a normal boot, when the machine is ready for logins and network services. `default.target` belongs to your user instance, so a root service uses `multi-user.target` instead.

## Root has its own image store

Root does not see the images of `student`. Each user has a separate container store, and root's store is in `/var/lib/containers/storage`. Compare the two:

```sh
podman image exists docker.io/library/nginx:1.30.8-alpine && echo student has it
sudo podman image exists docker.io/library/nginx:1.30.8-alpine || echo root does not
```

The two commands look in two different stores. When the second one prints `root does not`, the service would make `podman run` pull the image into root's store from the registry on its first start. To avoid that download, copy the image from your store into root's store. `podman save` writes the image as an archive to its output, and `sudo podman load` reads that archive into root's store:

```sh
podman save docker.io/library/nginx:1.30.8-alpine | sudo podman load
```

```text
Getting image source signatures
Copying blob sha256:152a5a0b288b44ba0ec5eb9bbcd09abbbdd1ee8178f6d61f51a956a545cd7985
...
Copying config sha256:1d470c503b923f348600398423c1cd4b0bb0681cc53336ad286704e8df448f82
Writing manifest to image destination
Loaded image: docker.io/library/nginx:1.30.8-alpine
```

This output is shortened: it lists one `Copying blob` line per layer.

## Start the system service

The system instance runs its generators when it reloads, the same as your user instance. Every command now uses `sudo systemctl`, without `--user`:

```sh
sudo systemctl daemon-reload
sudo systemctl start beacon.service
```

Then check the result:

```sh
sudo systemctl status beacon.service --no-pager
sudo systemctl is-enabled beacon.service
curl -s http://localhost/ | grep title
```

```text
● beacon.service - beacon web server on port 80
     Loaded: loaded (/etc/containers/systemd/beacon.container; generated)
     Active: active (running) since Thu 2026-12-10 08:26:36 CET; 313ms ago
generated
<title>Welcome to nginx!</title>
```

The outputs on this page were captured on a Podman 6.1.0 machine with other names and a file in `/run/containers/systemd/`, then changed to match this page; the status output is also shortened. The generator wrote the unit to `/run/systemd/generator/` and linked it into `multi-user.target.wants`, so the service starts on every boot. No linger is needed, because the system instance always runs.

The container belongs to root, so it shows in `sudo podman ps` and not in your own `podman ps`:

```sh
podman ps --filter name=beacon --format '{{.Names}}'
sudo podman ps --filter name=beacon --format '{{.Names}} {{.Status}}'
```

```text
beacon Up Less than a second
```

The first command prints nothing; the line comes from the second. `sudo podman quadlet list` lists root's Quadlet files in the same way that `podman quadlet list` lists yours.

![Diagram: a user file in ~/.config/containers/systemd is read by the user instance with systemctl --user and WantedBy=default.target, and needs linger; a root file in /etc/containers/systemd is read by the system instance with sudo systemctl and WantedBy=multi-user.target](images/user-and-system-instance.svg)

## Remove the system service

Stop the service, delete the file and reload, so the generator forgets the unit:

```sh
sudo systemctl stop beacon.service
sudo rm /etc/containers/systemd/beacon.container
sudo systemctl daemon-reload
```

You can now run a container as a service of the whole machine, and you know the cost: it runs as root. Keep every service that does not need root in your own user instance.

## Common pitfalls

> [!WARNING]
> - A root file needs `sudo systemctl`, a user file needs `systemctl --user`. The other command answers that the unit could not be found.
> - Use `WantedBy=multi-user.target` for a root service. `default.target` is for user services.
> - Root has its own image store. Copy or pull the image as root, or the first start downloads it.
> - A root container does not show in your rootless `podman ps`. Use `sudo podman ps`.
> - Use root only for what needs it, such as a port below 1024.
