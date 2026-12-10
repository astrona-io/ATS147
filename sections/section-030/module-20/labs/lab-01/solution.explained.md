---
title: Why it works
order: 20
summary: Which part of Podman and systemd runs the health action, waits for the healthy container and rolls the update back.
---
# Roll Back A Broken Auto-Update Of A Quadlet Service — Why It Works

This page explains which component does each part of the work.

## Quadlet turns the file into a service

Quadlet is the systemd generator of Podman: on `systemctl --user daemon-reload` it reads `beacon-147.container` and writes `beacon-147.service`. It turns `AutoUpdate=registry` into the label `io.containers.autoupdate=registry`, `HealthOnFailure=kill` into `--health-on-failure kill` and `Notify=healthy` into `--sdnotify=healthy`. It copies the `[Service]` section, with `Restart=on-failure`, into the unit as it is. The graders read these settings back with `podman inspect` and `systemctl --user show`.

## systemd waits for a healthy container

The generated unit has `Type=notify`: systemd marks the start as done only when it gets a ready message. With `--sdnotify=healthy`, Podman sends that message after the first health check passes. A container that never turns healthy never sends it, so the start fails.

## Podman kills, systemd restarts

The health check runs every 5 seconds. After 2 failures in a row Podman marks the container `unhealthy` and kills it. conmon, the main process of the unit, exits with status 137, and systemd starts the unit again because of `Restart=on-failure`.

## podman auto-update rolls back

`podman auto-update` finds every container with the label `io.containers.autoupdate=registry`. It compares the image in the registry with the image the container runs, pulls the new one and restarts the unit. The new release has no home page, so nginx answers `403`, the health check fails twice and Podman kills the container before it turns healthy. The restart fails. Because `--rollback` is on by default, `podman auto-update` tags the previous image as `localhost:5000/beacon-147:stable` again and restarts the unit a second time. That container turns healthy, and the result is `rolled back`.
