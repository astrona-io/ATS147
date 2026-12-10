---
title: Why it works
order: 20
summary: How the Quadlet generator turns a .kube file into a service that runs podman kube play, and how the grader checks it without a reboot.
---
# Run A Kubernetes Pod As A User Service With A Kube Unit — Why It Works

This page explains which component does each part of the work.

## The generator writes the unit

`systemctl --user daemon-reload` makes your systemd user instance run the Quadlet generator. It reads `beacon-147.kube`, makes the relative `Yaml=` path absolute against the folder of the unit file, and writes `beacon-147.service`. Its `ExecStart` runs `podman kube play --replace --service-container=true --annotation=io.containers.autoupdate=registry --publish 8147:80` with the YAML file, and its `ExecStopPost` runs `podman kube down` with the same file.

## Podman creates the pod

`podman kube play` creates the pod `beacon-147` with an infra container and one container per entry in the YAML file, named `<pod>-<container>`, so `web` becomes `beacon-147-web`. `--publish 8147:80` publishes the port even though the YAML file sets no `hostPort`. `--service-container=true` adds a service container, which systemd watches as the main process of the service.

## Boot and auto-update

The generator read `WantedBy=default.target` and linked `beacon-147.service` into `default.target.wants`, so `systemctl --user is-enabled` answers `generated`. With linger on, the user instance starts at boot and starts the service. `AutoUpdate=registry` became the annotation `io.containers.autoupdate=registry` on the container, which `podman auto-update` reads.

## What the checks read

The checks read the `.kube` file, `is-enabled` and the link in `default.target.wants`, never a reboot. Then they check that the service is active, the pod runs, `beacon-147-web` carries the label `PODMAN_SYSTEMD_UNIT=beacon-147.service` and the auto-update annotation, and port 8147 serves the nginx page.
