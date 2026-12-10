# Summary

Quadlet has a file type for each Podman object that a service needs. A `.network` file runs `podman network create` and a `.volume` file runs `podman volume create`, each as a one-shot service that stays active after its command finishes. `NetworkName=` and `VolumeName=` set the real names; without them, Quadlet adds the prefix `systemd-`. Both commands use `--ignore`, so a change to an existing network or volume needs you to remove the object first.

A `.image` file pulls an image with `podman image pull`, and a `.build` file builds one with `podman build`. A build needs `ImageTag=` and a Containerfile, and `SetWorkingDirectory=file` makes the folder of the Containerfile the build context. A build service shows `inactive (dead)` after a good build, which is normal.

A container uses these objects by naming their files: `Network=starfleet.network`, `Volume=cargo.volume:/data`, `Image=nginx.image` or `Image=bridge.build`. The generator puts the real names into `podman run` and adds `Requires=` and `After=`, so systemd creates the objects before the container starts.

A `.kube` file runs a Kubernetes YAML file as one service with `podman kube play --replace --service-container=true`, and removes the pod with `podman kube down` when the service stops. A relative `Yaml=` path is relative to the folder of the unit file. `PublishPort=` publishes a port even when the YAML file sets none, and `AutoUpdate=registry` marks the containers for `podman auto-update`.

Key facts to remember:

- `<name>.network` becomes `<name>-network.service`, `<name>.volume` becomes `<name>-volume.service`, `<name>.image` becomes `<name>-image.service`, `<name>.build` becomes `<name>-build.service`, and `<name>.kube` becomes `<name>.service`.
- Name the Quadlet file, not the Podman object, to get the start order.
- Unit files have no `~` and no shell variables; write full paths.
- `podman quadlet list` shows every Quadlet file with its service and status.

<!-- astrona:playground:destroy -->
