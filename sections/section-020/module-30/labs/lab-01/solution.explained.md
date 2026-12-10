---
title: Why it works
order: 20
summary: Which component rejected the file, which one failed at start, and how each fix removes one cause.
---
# Fix A Quadlet Web Server That Does Not Start — Why It Works

This page explains which component reported each problem and why each fix works.

## The generator rejected the file

The Quadlet generator is the program that systemd runs on every `systemctl --user daemon-reload`. It reads each Quadlet file in `~/.config/containers/systemd/` and writes a service unit for it. It accepts only keys that Quadlet knows, so `ContainerNmae` made it skip `beacon-147.container` and write no `beacon-147.service`. That is why systemd answered `Unit beacon-147.service not found.` and not a start error.

The value of `Pod=` names a Quadlet file, not a pod. The generator looks for `starfleet.pod` among your Quadlet files and finds none, so it rejects the file for that reason too. The generator stops at the first problem in a file, so after one fix the dry run shows the next one. `starfleet-147.pod` was correct from the start: it became `starfleet-147-pod.service`, and with `Pod=starfleet-147.pod` the generator makes `beacon-147.service` need that service.

## systemd started the pod, and Podman failed

After the fix, the unit exists, and the failure moves to the start. systemd starts `starfleet-147-pod.service` first, because `beacon-147.service` needs it. Podman tries to create the pod with port 8147, but `probe-147` already holds that port. Only one program can hold a host port, so Podman stops with an error, and systemd reports a failed dependency job for `beacon-147.service`.

The generated pod unit has `Restart=on-failure`, so systemd tries the pod again a few times. When the tries come too fast, systemd stops with `Start request repeated too quickly` and refuses new starts for a short time. `systemctl --user reset-failed` clears that state.

## How the checks see the result

The grader reads both files and asks systemd for the `LoadState` of both units, which is `loaded` only when the generator wrote them and systemd read them. It inspects the container `beacon-147`: the `Pod` field must be the ID of the pod `starfleet-147`, and the label `PODMAN_SYSTEMD_UNIT=beacon-147.service`, which only the generated unit sets, proves that systemd started it. Last, it checks that both services are active and that port 8147 serves the nginx page.
