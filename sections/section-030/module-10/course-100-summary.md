# Summary

A running container is not always a working one. A health check is a command that Podman runs inside the container on a timer: exit code 0 means healthy, 1 means unhealthy. `--health-cmd`, `--health-interval`, `--health-retries` and `--health-timeout` set the command and its timing, and `podman ps` shows `(healthy)` or `(unhealthy)` next to the status. `podman healthcheck run` runs the check at once and exits with the same code.

When the failures in a row reach the retries, the container turns unhealthy, and `--health-on-failure` decides what Podman does: `none`, `kill`, `restart` or `stop`. With `restart`, Podman restarts the same container, which fixes a hung process but not a missing file. In a Quadlet file the same settings are `HealthCmd=`, `HealthInterval=`, `HealthRetries=`, `HealthTimeout=` and `HealthOnFailure=`.

`podman auto-update` keeps services on the newest image of their tag. The container must run in a systemd unit, use a full image name and carry the label `io.containers.autoupdate`, which the Quadlet key `AutoUpdate=registry` sets. `--dry-run` shows `pending` when the registry holds a newer image. A real run pulls it and restarts the unit, and rolls back to the old image if the unit fails. `podman-auto-update.timer` runs the update once a day after you enable it.

Key facts to remember:

- The default `--health-on-failure` is `none`.
- The health command runs inside the container, with the tools of the image.
- `registry` compares with the registry; `local` compares with local storage.

<!-- astrona:playground:destroy -->
