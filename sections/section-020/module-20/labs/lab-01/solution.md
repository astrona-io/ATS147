---
title: Terminal walkthrough
order: 10
summary: Write a .network, a .volume and a .build file, connect them in a .container file, reload systemd and start the service.
---
# Build And Run A Web Server With Quadlet Network, Volume And Build Units — Solution

You solve this lab with four Quadlet files and two `systemctl --user` commands. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task. The outputs below were captured on a Podman 6.1.0 machine with other names, another port and another user, then changed to match this lab.

## Step 1: look at the starting state

Look at the build folder and create the Quadlet folder:

```sh
cat ~/bridge-147-site/Containerfile
mkdir -p ~/.config/containers/systemd
```

```text
FROM docker.io/library/nginx:1.30.8-alpine
COPY index.html /usr/share/nginx/html/index.html
```

Every check fails at this point, because none of the Quadlet files exist.

## Step 2: write the network and volume files (check `network-volume`)

Save this as `~/.config/containers/systemd/starfleet-147.network`:

```ini
[Network]
NetworkName=starfleet-147
Subnet=10.147.0.0/24
```

Save this as `~/.config/containers/systemd/cargo-147.volume`:

```ini
[Volume]
VolumeName=cargo-147
```

The network and the volume do not exist yet. systemd creates them in Step 4, when it starts the container service; the check `network-volume` passes then.

## Step 3: write the build file (check `build-unit`)

Save this as `~/.config/containers/systemd/bridge-147.build`:

```ini
[Build]
ImageTag=localhost/bridge-147:1.0
File=/home/student/bridge-147-site/Containerfile
SetWorkingDirectory=file
```

Then let the Quadlet generator read your files and check the build command:

```sh
systemctl --user daemon-reload
systemctl --user cat bridge-147-build.service | grep -E 'WorkingDirectory|ExecStart'
```

```text
WorkingDirectory=/home/student/bridge-147-site
ExecStart=/usr/bin/podman build --tag localhost/bridge-147:1.0 --file /home/student/bridge-147-site/Containerfile
```

The image is built in Step 4; the check `build-unit` passes then.

## Step 4: write the container file and start it (check `service-running`)

Save this as `~/.config/containers/systemd/bridge-147.container`:

```ini
[Container]
ContainerName=bridge-147
Image=bridge-147.build
Network=starfleet-147.network
Volume=cargo-147.volume:/data
PublishPort=8147:80
```

Start it:

```sh
systemctl --user daemon-reload
systemctl --user start bridge-147.service
```

Then check the result:

```sh
systemctl --user is-active bridge-147.service
podman inspect bridge-147 --format '{{.ImageName}}'
curl -s http://localhost:8147/
```

```text
active
localhost/bridge-147:1.0
<h1>bridge-147 status page</h1>
```

systemd ran the network, volume and build services first, then started the container. The checks `network-volume`, `build-unit` and `service-running` pass.

## Step 5: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
