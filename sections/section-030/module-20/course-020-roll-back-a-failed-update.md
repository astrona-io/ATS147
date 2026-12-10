# Roll Back A Failed Update

`podman auto-update` pulls a newer image for a service and restarts its systemd unit. That is fine when the new image works. When it does not, the service is down until someone notices. Podman has an answer: if the restart fails, it rolls back. It tags the previous image with the service's image name again and restarts the unit a second time. This part pushes a broken image on purpose and watches the rollback happen.

## Put the service on a registry image

Auto-update needs a full image name in a registry, a running systemd unit and the label `io.containers.autoupdate`, which the Quadlet key `AutoUpdate=registry` sets. The playground has an image registry on `localhost:5000`. Put the working nginx image there under the tag `stable`:

```sh
podman tag docker.io/library/nginx:1.30.8-alpine localhost:5000/beacon:stable
podman push localhost:5000/beacon:stable
```

Save this as `~/.config/containers/systemd/beacon.container`:

```ini
[Unit]
Description=Beacon web server

[Container]
ContainerName=beacon
Image=localhost:5000/beacon:stable
PublishPort=8080:80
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
systemctl --user restart beacon.service
```

Then check the result:

```sh
podman ps --filter name=beacon --format '{{.Names}} {{.Status}}'
```

```text
beacon Up 1 second (healthy)
```

The outputs on this page were captured with another container name, registry port and host port, then changed to match this page. The service runs the working image, and it waits for a healthy container before systemd reports it as started.

## Push a broken release

A broken release often still starts. In this one, the web server runs but its home page is gone: nginx answers `403 Forbidden`, so the health command fails. The label `org.opencontainers.image.version` marks the release, so you can tell the two images apart later.

Save this as `Containerfile`:

```
FROM docker.io/library/nginx:1.30.8-alpine
LABEL org.opencontainers.image.version=2.0
RUN rm /usr/share/nginx/html/index.html
```

Build it:

```sh
podman build -t localhost:5000/beacon:stable .
podman push localhost:5000/beacon:stable
```

Then check the result:

```sh
podman auto-update --dry-run
```

```text
            UNIT            CONTAINER              IMAGE                         POLICY      UPDATED
            beacon.service  667326ee2629 (beacon)  localhost:5000/beacon:stable  registry    pending
```

`pending` means the registry holds a different image for the tag than the one the container runs. The local tag `localhost:5000/beacon:stable` already points to the broken image, because the build gave it that name. The running container does not change: it keeps the image it started from until the unit restarts.

## Watch the rollback

Run the update for real:

```sh
podman auto-update
```

```text
            UNIT            CONTAINER              IMAGE                         POLICY      UPDATED
            beacon.service  667326ee2629 (beacon)  localhost:5000/beacon:stable  registry    rolled back
```

The pull progress lines are left out. The whole run took about 6 seconds. Four things happened, and the journal of `beacon.service` shows each one:

1. `podman auto-update` pulled the image from the registry and asked systemd to restart `beacon.service`.
2. systemd stopped the old container and started a new one from the broken image. Its health check got `403` twice, 5 seconds apart, so Podman marked it `unhealthy` and killed it. conmon exited with status 137 before the container ever turned healthy, so systemd logged `Failed to start beacon.service - Beacon web server.`
3. `podman auto-update` saw the failed restart. It tagged the previous image as `localhost:5000/beacon:stable` again.
4. It restarted the unit a second time. The new container came from the working image, turned healthy, and systemd logged `Started beacon.service - Beacon web server.`

![Diagram: podman auto-update pulls the new image and restarts beacon.service; the new container never turns healthy, so the start fails; Podman tags the previous image again and restarts the unit, which runs the working image](images/rollback-flow.svg)

Then check which image the service runs now:

```sh
podman inspect beacon --format '{{.Image}}'
podman image inspect localhost:5000/beacon:stable --format '{{.Id}}'
podman images --format '{{.ID}} {{.Repository}}:{{.Tag}}' | grep 9079796
```

```text
1d470c503b923f348600398423c1cd4b0bb0681cc53336ad286704e8df448f82
1d470c503b923f348600398423c1cd4b0bb0681cc53336ad286704e8df448f82
9079796ea147 <none>:<none>
```

The container runs the working image, and the local tag points to it again. The broken image `9079796ea147` (the ID from the build) lost its name and stays in the store until you remove it. The registry still has the broken image under `stable`, so `podman auto-update --dry-run` shows `pending` again, and the next run tries the same update again. A rollback protects the service; it does not fix the release. Push a working image to the tag to end the loop.

## Why Notify=healthy matters

The rollback works only when the restart fails. The `podman auto-update` documentation says this directly: a failed unit is best detected when the container sends the ready message, because then the restart waits for it. Without that, the restart can succeed even if the container fails shortly after.

To see the difference, the same test ran again with the line `Notify=healthy` removed from the file. `podman inspect beacon --format '{{.Config.SdNotifyMode}}'` then printed `conmon`, the default: Podman sends the ready message as soon as the container starts. The broken image was pushed again, and the update reported success (the output is shortened to the `beacon` line):

```text
            UNIT            CONTAINER              IMAGE                         POLICY      UPDATED
            beacon.service  15147f5cf973 (beacon)  localhost:5000/beacon:stable  registry    true
```

The broken container started, so systemd reported the restart as done, and `podman auto-update` had nothing to roll back. A few seconds later the health action killed the container, and `Restart=on-failure` started it again from the same broken image. After 15 seconds, `systemctl --user show beacon.service -p NRestarts` showed `NRestarts=2`, and the container status stayed `(starting)`: the service went round in a restart loop on the broken image.

You now know the three settings that make a safe self-updating service: `AutoUpdate=registry` to update, `Notify=healthy` so that a broken image fails the start, and `HealthOnFailure=kill` with `Restart=on-failure` so that a container that breaks later is started again. The question left open is what happens to the registry: the broken image is still under the tag until someone replaces it.

## Common pitfalls

> [!WARNING]
> - Without `Notify=healthy` (or a program that sends its own ready message), a broken image that starts is reported as `true`, and no rollback happens.
> - A rollback changes only the local tag. The registry still serves the broken image, and the next `podman auto-update` tries it again.
> - `--rollback` is on by default. `podman auto-update --rollback=false` leaves a failed unit failed.
> - Start the service before you push a broken image. A unit started after the push creates its container from the broken local tag and fails at once.
