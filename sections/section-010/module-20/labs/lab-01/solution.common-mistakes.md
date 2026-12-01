---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Run A Web Server As A User Service That Survives A Reboot — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it.

## No daemon-reload

Symptom: `systemctl --user start beacon-147.service` prints `Unit beacon-147.service could not be found.`

systemd has not run the generator since you saved the file. Run `systemctl --user daemon-reload`, then start the service again.

## Trying systemctl enable

Symptom: `systemctl --user enable beacon-147.service` prints `Failed to enable unit: ... is transient or generated`.

Quadlet units cannot be enabled. Put `[Install]` and `WantedBy=default.target` in the file and run `systemctl --user daemon-reload`.

## No linger

Symptom: `starts-at-boot` fails with "Linger is not on for student".

Without linger, your user instance starts only when you log in. Run `sudo loginctl enable-linger student`.

## Running the container by hand

Symptom: `service-running` fails with "beacon-147 must be started by beacon-147.service".

A container from `podman run` is not a service. Remove it with `podman rm -f beacon-147`, then start `beacon-147.service`.

## The file in the wrong folder

Symptom: `unit-file` fails with "Missing file ~/.config/containers/systemd/beacon-147.container".

User Quadlet files go in `~/.config/containers/systemd/`, and the extension must be `.container`.

## Using sudo systemctl

Symptom: `sudo systemctl start beacon-147.service` prints that the unit could not be found.

Your Quadlet file belongs to your user instance. Use `systemctl --user` without `sudo`.
