---
title: Why it works
order: 20
summary: How the Quadlet generator, default.target and linger together bring the service back after a reboot, and how the grader checks that without a reboot.
---
# Run A Web Server As A User Service That Survives A Reboot — Why It Works

This page explains which component does each part of the work.

## The generator writes the unit

`systemctl --user daemon-reload` makes your systemd user instance run its generators. The Quadlet generator reads `beacon-147.container` and writes `beacon-147.service`. Its `ExecStart` is a `podman run --name beacon-147 --replace --rm --sdnotify=conmon -d --publish 8147:80` command built from your keys. When you start the service, systemd runs that command, and conmon tells systemd when the container is up.

## The boot chain

Three links bring the service back after a reboot. Linger makes systemd start the user instance of `student` at boot. The user instance starts `default.target`. The generator read `WantedBy=default.target` and linked `beacon-147.service` into `default.target.wants`, so the target starts the service. This is why `systemctl --user is-enabled` answers `generated`, and why `systemctl --user enable` is not needed.

## How the check works without a reboot

The grader never reboots the machine. It reads `Linger=yes` from `loginctl`, checks that `is-enabled` answers `generated`, and checks that the link in `default.target.wants` exists. Then it checks that the service is active, that the container `beacon-147` carries the label `PODMAN_SYSTEMD_UNIT=beacon-147.service` that Quadlet sets, and that port 8147 serves the nginx page.
