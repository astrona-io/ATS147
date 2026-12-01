# Quadlet Container Units

systemd is the program that starts and stops services on most Linux systems. It reads unit files: small text files that say what to run and when. Writing a correct unit file for a container by hand is hard, because systemd must know how Podman starts, stops and cleans up. Quadlet writes that unit for you from a much shorter file.

## The container file

A Quadlet file looks like a systemd unit file, with one extra section that describes the container. Each line in the section is a key, an equals sign and a value. For your own user, Quadlet reads the files in `~/.config/containers/systemd/`. Create that folder first:

```sh
mkdir -p ~/.config/containers/systemd
```

Save this as `~/.config/containers/systemd/beacon.container`:

```ini
[Unit]
Description=beacon web server

[Container]
ContainerName=beacon
Image=docker.io/library/nginx:1.30.8-alpine
PublishPort=8080:80
```

The `[Unit]` section is plain systemd; `Description` is the text that `systemctl status` shows. The `[Container]` section is for Quadlet. `ContainerName` sets the container name; without it, Quadlet names the container `systemd-beacon`. `Image` is the image, and `PublishPort` is the same as `-p` on `podman run`. The file name decides the service name: `beacon.container` becomes `beacon.service`.

## The generator

systemd does not read `.container` files itself. Podman installs a systemd generator, a small program that systemd runs every time it reloads its configuration. The Quadlet generator reads your `.container` file and writes a full `beacon.service` unit into a folder under `/run`. Tell systemd to reload, then start the service:

```sh
systemctl --user daemon-reload
systemctl --user start beacon.service
```

`--user` means your own systemd user instance, the systemd that runs your services as `student`. You need no `sudo`. Then check the result:

```sh
systemctl --user status beacon.service --no-pager
```

```text
● beacon.service - beacon web server
     Loaded: loaded (/home/student/.config/containers/systemd/beacon.container; generated)
     Active: active (running) since Tue 2026-12-01 12:42:52 CET; 2s ago
```

This output is shortened; it also shows drop-in files, the process list and the last log lines. The outputs on this page were captured on a Podman 6.1.0 machine with other names, another port and another user, then changed to match this page. The word `generated` means the generator made this unit from your file.

![Diagram: the file beacon.container in ~/.config/containers/systemd goes through the Quadlet generator on systemctl --user daemon-reload and becomes beacon.service, which runs podman run --name beacon](images/quadlet-generator.svg)

To see the unit that the generator wrote, ask systemd for it:

```sh
systemctl --user cat beacon.service
```

```text
[Service]
Environment=PODMAN_SYSTEMD_UNIT=%n
KillMode=mixed
ExecStop=/usr/bin/podman rm -v -f -i beacon
ExecStopPost=-/usr/bin/podman rm -v -f -i beacon
Delegate=yes
Type=notify
NotifyAccess=all
SyslogIdentifier=%N
ExecStart=/usr/bin/podman run --name beacon --replace --rm --cgroups=split --sdnotify=conmon -d --publish 8080:80 docker.io/library/nginx:1.30.8-alpine
```

The output is shortened to the `[Service]` section. `ExecStart` is the `podman run` command that Quadlet built from your keys. `--sdnotify=conmon` lets conmon, the small process that watches the container, tell systemd when the container is up. `--rm` and `ExecStop` remove the container when the service stops, so every start creates a fresh container from the image.

## podman quadlet

The `podman quadlet` command manages the files for you. `list` shows your Quadlet files and the state of their services:

```sh
podman quadlet list
```

```text
NAME              UNIT NAME       PATH ON DISK                                              STATUS          APPLICATION  POD
beacon.container  beacon.service  /home/student/.config/containers/systemd/beacon.container  active/running
```

`podman quadlet print beacon.container` prints the file. `podman quadlet install <file>` copies a file into `~/.config/containers/systemd/` and reloads systemd, and `podman quadlet rm beacon.container` deletes the file and reloads systemd. Use `rm --force` to remove a Quadlet whose service still runs.

## Why not podman generate systemd

Older guides use `podman generate systemd` to write unit files from a running container. That command is deprecated: its help text says "It is recommended to use Quadlets for running containers and pods under systemd." The generated files were long, tied to one container ID and hard to change. A Quadlet file is short, you can read it, and the generator rebuilds the unit on every reload, so a new Podman version brings a correct unit without any work from you.

You can now run a container as a user service and read the unit that Quadlet made for it. What is still open is how to start this service when the machine boots.

## Common pitfalls

> [!WARNING]
> - After you change a Quadlet file, run `systemctl --user daemon-reload`, or systemd keeps the old unit.
> - A file in the wrong folder, or with the wrong extension, produces no service: `systemctl` says `Unit beacon.service could not be found.`
> - Use `systemctl --user`, not `sudo systemctl`. Your Quadlet files belong to your user instance.
> - Without `ContainerName=`, the container is called `systemd-beacon`, not `beacon`.
