# Summary

A health action decides what happens when a container turns unhealthy. `HealthOnFailure=` takes `none`, `kill`, `restart` or `stop`. Inside a systemd unit, the Podman documentation advises `kill` or `stop` and leaves the restart to systemd. With `HealthOnFailure=kill`, Podman kills the container, conmon exits with status 137, and `Restart=on-failure` in the `[Service]` section makes systemd start the unit again. systemd logs the failure and counts it in `NRestarts`, which a restart by Podman itself would hide.

A Quadlet `.container` unit is a notify service: systemd waits for a ready message before it marks the start as done. By default Podman sends that message when the container starts. `Notify=healthy`, which becomes `--sdnotify=healthy`, makes Podman wait until the container turns healthy, and it needs `HealthCmd=`. A container that never turns healthy now fails the start instead of hiding behind an `active` unit.

`podman auto-update` uses that failed start. When the restart after a pull fails, it tags the previous image with the service's image name again and restarts the unit once more, and it reports `rolled back`. `--rollback` is on by default. Without `Notify=healthy`, a broken image that starts is reported as `true`, and the service ends up in a restart loop on the broken image.

Key facts to remember:

- A rollback changes only the local tag; the registry still holds the broken image, and the next update tries it again.
- After a rollback, the broken image stays in the store without a name.
- `Restart=` belongs in `[Service]`; in `[Container]` Quadlet rejects it.

<!-- astrona:playground:destroy -->
