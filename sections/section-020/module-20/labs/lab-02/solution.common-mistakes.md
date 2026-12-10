---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Run A Kubernetes Pod As A User Service With A Kube Unit — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it.

## Running the pod by hand

Symptom: `service-running` fails with "beacon-147 must be started by beacon-147.service, not by podman kube play".

A pod from `podman kube play` is not a service. Remove it with `podman kube down ~/.config/containers/systemd/beacon-147.yaml`, then start `beacon-147.service`.

## A wrong Yaml= path

Symptom: `beacon-147.service` fails to start, and `journalctl --user -u beacon-147.service` shows that the YAML file cannot be read.

A relative path is relative to the folder of the `.kube` file. Write `Yaml=beacon-147.yaml` and keep both files in `~/.config/containers/systemd/`.

## The port in the wrong place

Symptom: `kube-unit` fails with "beacon-147.kube must set PublishPort=8147:80".

Do not change the YAML file. Set the host port with `PublishPort=8147:80` in the `[Kube]` section.

## Trying systemctl enable

Symptom: `systemctl --user enable beacon-147.service` prints `Failed to enable unit: ... is transient or generated`.

Quadlet units cannot be enabled. Put `[Install]` and `WantedBy=default.target` in the file and run `systemctl --user daemon-reload`.

## No daemon-reload

Symptom: `systemctl --user start beacon-147.service` prints `Unit beacon-147.service could not be found.`

Run `systemctl --user daemon-reload` after every change to a Quadlet file.
