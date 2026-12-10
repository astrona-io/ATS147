---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Build And Run A Web Server With Quadlet Network, Volume And Build Units — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it.

## The build context is the Quadlet folder

Symptom: `bridge-147.service` fails to start, and `journalctl --user -u bridge-147-build.service` shows `COPY index.html` failing with `no such file or directory`.

With `SetWorkingDirectory=unit`, or a relative `File=` path, `podman build` runs in the wrong folder. Use the full path in `File=` and `SetWorkingDirectory=file`.

## A tilde in File=

Symptom: the build fails because the Containerfile cannot be found.

A unit file does not expand `~` or `$HOME`. Write `/home/student/bridge-147-site/Containerfile`.

## Naming the object, not the file

Symptom: `service-running` fails with "bridge-147.container must use Image=bridge-147.build" (or the network or volume line).

`Image=localhost/bridge-147:1.0` or `Network=starfleet-147` names a Podman object, so systemd does not build or create it first. Name the Quadlet files.

## No NetworkName= or VolumeName=

Symptom: `network-volume` fails, and `podman network ls` shows `systemd-starfleet-147`.

Without these keys, Quadlet adds the prefix `systemd-`. Add the keys, remove the old network or volume, reload systemd and restart the service.

## No daemon-reload

Symptom: `systemctl --user start bridge-147.service` prints `Unit bridge-147.service could not be found.`

Run `systemctl --user daemon-reload` after every change to a Quadlet file.
