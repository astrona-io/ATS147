---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Roll Back A Broken Auto-Update Of A Quadlet Service — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it. After each change to the Quadlet file, run `systemctl --user daemon-reload` and restart the service.

## Notify=healthy missing

Symptom: `unit-settings` fails with "systemd must wait until beacon-147 is healthy (Notify=healthy)". Later, `podman auto-update` reports `true` instead of `rolled back`, and `rolled-back` fails with "beacon-147 runs the new release, not the previous image".

Add `Notify=healthy` to `[Container]`. Then tag the previous image again yourself, or start over from the push.

## Restart= in the wrong section

Symptom: `systemctl --user start beacon-147.service` reports that the unit is not found, and every check fails with "The container beacon-147 does not exist".

Quadlet rejects `Restart=` in `[Container]` and writes no unit. Put it in `[Service]`.

## Build before the first start

Symptom: the service fails at its first start, and `rolled-back` fails because no update was tried.

The build gives the local tag to the new release. Start the service first, then build and push. If it already happened, run `podman tag` with the nginx image to put `localhost:5000/beacon-147:stable` back, start the service, then build and push again.

## Release built but not pushed

Symptom: `new-release-pushed` fails, and `podman auto-update --dry-run` shows `false`.

`podman auto-update` compares with the registry, not with the local store. Run `podman push localhost:5000/beacon-147:stable`.

## Health check on the published port

Symptom: the container never turns healthy, and the first start already fails.

The health command runs inside the container, where nginx listens on port 80. Request `http://127.0.0.1/`, not port 8147.
