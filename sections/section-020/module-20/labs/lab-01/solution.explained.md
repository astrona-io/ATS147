---
title: Why it works
order: 20
summary: How the Quadlet generator turns four files into services that systemd starts in the right order.
---
# Build And Run A Web Server With Quadlet Network, Volume And Build Units — Why It Works

This page explains which component does each part of the work.

## The generator writes four services

`systemctl --user daemon-reload` makes your systemd user instance run the Quadlet generator. It turns `starfleet-147.network` into `starfleet-147-network.service`, which runs `podman network create --ignore --subnet 10.147.0.0/24 starfleet-147`. It turns `cargo-147.volume` into `cargo-147-volume.service`, which runs `podman volume create --ignore cargo-147`. Both are one-shot services with `RemainAfterExit=yes`, so they stay active.

The generator turns `bridge-147.build` into `bridge-147-build.service`, a one-shot service that runs `podman build` in `/home/student/bridge-147-site`, because `SetWorkingDirectory=file` sets the folder of the Containerfile as the working directory. That folder is the build context, so the `COPY index.html` line finds its file. Podman uses the nginx image already in your store, so the build needs no registry.

## systemd starts them in order

`Image=bridge-147.build`, `Network=starfleet-147.network` and `Volume=cargo-147.volume:/data` name Quadlet files. The generator puts the real names into the `podman run` command of `bridge-147.service` and adds `Requires=` and `After=` for the three other services. When you start `bridge-147.service`, systemd starts the network, volume and build services first.

## What the checks read

The checks read your four files, then ask Podman about the objects: the network `starfleet-147` must use `10.147.0.0/24`, the volume `cargo-147` and the image `localhost/bridge-147:1.0` must exist. The container `bridge-147` must carry the label `PODMAN_SYSTEMD_UNIT=bridge-147.service` that Quadlet sets, run the built image, sit on `starfleet-147` with `cargo-147` at `/data`, and serve the page on port 8147.
