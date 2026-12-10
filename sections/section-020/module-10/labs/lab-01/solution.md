---
title: Terminal walkthrough
order: 10
summary: Write a Quadlet file with WantedBy=default.target, turn on linger, reload systemd and start the user service.
---
# Run A Web Server As A User Service That Survives A Reboot — Solution

You solve this lab with one Quadlet file and a few `systemctl --user` commands. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task.

## Step 1: look at the starting state

Check linger and the Quadlet folder:

```sh
loginctl show-user student -p Linger
ls ~/.config/containers/systemd
```

The first command prints `Linger=no`. The second prints `ls: cannot access '/home/student/.config/containers/systemd': No such file or directory`. Every check fails at this point. Create the folder:

```sh
mkdir -p ~/.config/containers/systemd
```

## Step 2: write the Quadlet file (check `unit-file`)

Save this as `~/.config/containers/systemd/beacon-147.container`:

```ini
[Unit]
Description=beacon-147 web server

[Container]
ContainerName=beacon-147
Image=docker.io/library/nginx:1.30.8-alpine
PublishPort=8147:80

[Install]
WantedBy=default.target
```

The check `unit-file` passes.

## Step 3: start at boot (check `starts-at-boot`)

Turn on linger, so systemd starts your user instance at boot without a login. This one command needs root:

```sh
sudo loginctl enable-linger student
```

Then let the Quadlet generator read your file:

```sh
systemctl --user daemon-reload
```

Then check the result:

```sh
loginctl show-user student -p Linger
systemctl --user is-enabled beacon-147.service
```

```text
Linger=yes
generated
```

The generator made `beacon-147.service` and linked it to `default.target` because of `WantedBy=default.target`. The check `starts-at-boot` passes.

## Step 4: start the service (check `service-running`)

```sh
systemctl --user start beacon-147.service
systemctl --user is-active beacon-147.service
curl -s http://localhost:8147/ | grep title
```

```text
active
<title>Welcome to nginx!</title>
```

The check `service-running` passes.

## Step 5: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
