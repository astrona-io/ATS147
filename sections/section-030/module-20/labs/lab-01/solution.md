---
title: Terminal walkthrough
order: 10
summary: Write the beacon-147 Quadlet service with a health action and Notify=healthy, push the broken release and let podman auto-update roll it back.
---
# Roll Back A Broken Auto-Update Of A Quadlet Service — Solution

You solve this lab with one Quadlet file and a few commands, in the order of the tasks. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task.

## Step 1: look at the starting state

```sh
podman ps -a
podman images --format '{{.Repository}}:{{.Tag}}'
cat ~/beacon-147/Containerfile
```

No container exists. The store has the nginx image and the tag `localhost:5000/beacon-147:stable`, and the `Containerfile` removes the home page of nginx. Every check fails at this point.

## Step 2: write and start the service (checks `unit-settings` and `health-action`)

All settings of the first two tasks belong in one Quadlet file. `AutoUpdate=registry` marks the service for `podman auto-update`, `Notify=healthy` makes systemd wait for a healthy container, the `Health` keys set the check and `HealthOnFailure=kill`, and `Restart=on-failure` in `[Service]` lets systemd start the unit again.

Save this as `~/.config/containers/systemd/beacon-147.container`:

```ini
[Unit]
Description=Beacon web server

[Container]
ContainerName=beacon-147
Image=localhost:5000/beacon-147:stable
PublishPort=8147:80
AutoUpdate=registry
HealthCmd=wget -q -O /dev/null -T 2 http://127.0.0.1/
HealthInterval=5s
HealthRetries=2
HealthTimeout=3s
HealthOnFailure=kill
Notify=healthy

[Service]
Restart=on-failure

[Install]
WantedBy=default.target
```

Start it:

```sh
systemctl --user daemon-reload
systemctl --user start beacon-147.service
```

Then check the result:

```sh
podman ps --filter name=beacon-147 --format '{{.Names}} {{.Status}}'
podman inspect beacon-147 --format '{{.Config.SdNotifyMode}} {{.Config.HealthcheckOnFailureAction}} {{index .Config.Labels "io.containers.autoupdate"}}'
```

```text
beacon-147 Up 1 second (healthy)
healthy kill registry
```

The outputs in this walkthrough were captured with another name, registry port and host port, then changed to match this lab. The checks `unit-settings` and `health-action` pass.

## Step 3: build and push the release (check `new-release-pushed`)

Start the service before this step. The build gives the local tag to the new image, so a unit started after the build would run the broken release at once.

```sh
podman build -t localhost:5000/beacon-147:stable ~/beacon-147
podman push localhost:5000/beacon-147:stable
podman auto-update --dry-run
```

```text
            UNIT                CONTAINER                  IMAGE                             POLICY      UPDATED
            beacon-147.service  667326ee2629 (beacon-147)  localhost:5000/beacon-147:stable  registry    pending
```

The build and push lines are left out. `pending` shows that the registry now holds a different image than the one `beacon-147` runs. The check `new-release-pushed` passes.

## Step 4: run the update (check `rolled-back`)

```sh
podman auto-update
```

```text
            UNIT                CONTAINER                  IMAGE                             POLICY      UPDATED
            beacon-147.service  667326ee2629 (beacon-147)  localhost:5000/beacon-147:stable  registry    rolled back
```

The pull lines are left out. The container from the new release got `403` from nginx twice, Podman killed it before it turned healthy, and the start failed. `podman auto-update` then tagged the previous image again and restarted the unit. Check that the service runs the previous image:

```sh
podman inspect beacon-147 --format '{{.Image}}'
podman image inspect localhost:5000/beacon-147:stable --format '{{.Id}}'
podman healthcheck run beacon-147 && echo healthy
```

```text
1d470c503b923f348600398423c1cd4b0bb0681cc53336ad286704e8df448f82
1d470c503b923f348600398423c1cd4b0bb0681cc53336ad286704e8df448f82
healthy
```

Both IDs are the same: the tag points to the previous image again, and the container runs it. The check `rolled-back` passes.

## Step 5: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
