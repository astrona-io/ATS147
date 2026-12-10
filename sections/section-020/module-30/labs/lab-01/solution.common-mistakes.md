---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Fix A Quadlet Web Server That Does Not Start — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it.

- **Only one mistake fixed.** The generator reports one problem per file. Symptom: the dry run still shows an error for `beacon-147.container`, and `units-generated` fails. Fix: run the dry run again after each change until it prints the unit.
- **`Pod=starfleet-147` without `.pod`.** Symptom: the generator still rejects the file. Fix: the value names the Quadlet file, so write `Pod=starfleet-147.pod`.
- **No `daemon-reload` after the fix.** Symptom: `Unit beacon-147.service not found.` stays, and `units-generated` says that systemd has no unit. Fix: run `systemctl --user daemon-reload`.
- **Port 8147 still taken.** Symptom: `A dependency job for beacon-147.service failed.` and `service-serving` fails. Fix: remove `probe-147` with `podman rm -f probe-147`. Do not change the port in `starfleet-147.pod`.
- **systemd refuses to start the pod.** Symptom: `Start request repeated too quickly` in the log of `starfleet-147-pod.service`. Fix: run `systemctl --user reset-failed starfleet-147-pod.service`, then start `beacon-147.service` again.
- **The container started with `podman run`.** Symptom: `pod-member` fails because the label `PODMAN_SYSTEMD_UNIT` is missing. Fix: remove that container and start `beacon-147.service`.
