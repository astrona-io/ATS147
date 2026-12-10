# Automatic Updates

A fix for your web server arrives as a new image under the same tag in a registry. A running container keeps the image it started from, so nothing changes until someone pulls the image and creates a new container. `podman auto-update` does this for every service that asks for it. It checks the registry, pulls a newer image, and restarts the systemd unit that runs the container.

## Mark a service for updates

Auto-update has three conditions. The container must run in a systemd unit, its image must have a full name with a registry, and it must carry the label `io.containers.autoupdate`. In a Quadlet file, the key `AutoUpdate=registry` sets this label. The playground has an image registry on `localhost:5000`, so first put an image there under the tag `stable`:

```sh
podman tag docker.io/library/nginx:1.30.8-alpine localhost:5000/beacon:stable
podman push localhost:5000/beacon:stable
```

Save this as `~/.config/containers/systemd/beacon.container`:

```ini
[Container]
ContainerName=beacon
Image=localhost:5000/beacon:stable
PublishPort=8080:80
AutoUpdate=registry
```

Start it:

```sh
systemctl --user daemon-reload
systemctl --user start beacon.service
```

Then check the result:

```sh
podman inspect beacon --format '{{index .Config.Labels "io.containers.autoupdate"}}'
```

```text
registry
```

The policy `registry` compares the image digest in the registry with the digest of the local image. The other policy, `local`, compares with an image in local storage only, for images you build on the same machine.

## Look before you update

`--dry-run` lists every service with an update policy and says whether an update waits, without changing anything:

```sh
podman auto-update --dry-run
```

```text
            UNIT            CONTAINER              IMAGE                         POLICY      UPDATED
            beacon.service  6715bf051faf (beacon)  localhost:5000/beacon:stable  registry    false
```

The outputs on this page were captured with another name and registry port, then changed to match this page. `false` means the registry has the same image as the local store. Now publish a new version under the same tag. Save this as `Containerfile`:

```
FROM localhost:5000/beacon:stable
RUN echo v2 > /usr/share/nginx/html/version.txt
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
            beacon.service  6715bf051faf (beacon)  localhost:5000/beacon:stable  registry    pending
```

`pending` means the registry has a newer image than the one the container runs.

## Apply the update

Without `--dry-run`, Podman pulls the new image and restarts `beacon.service`. systemd stops the old container and the unit's `podman run --replace` creates a new one from the new image:

```sh
podman auto-update
```

```text
            UNIT            CONTAINER              IMAGE                         POLICY      UPDATED
            beacon.service  6715bf051faf (beacon)  localhost:5000/beacon:stable  registry    true
```

The pull progress lines are left out. Then check the result:

```sh
curl -s http://localhost:8080/version.txt
systemctl --user is-active beacon.service
```

```text
v2
active
```

If the unit fails to start after the update, Podman rolls back: it goes back to the previous image and restarts the unit again. `--rollback` is on by default. To run updates without you, Podman ships the user unit `podman-auto-update.timer`, which runs `podman auto-update` once a day (`OnCalendar=daily`, with up to 15 minutes of random delay). Turn it on with `systemctl --user enable --now podman-auto-update.timer`.

![Diagram: a new image is pushed to the registry; podman auto-update compares digests, pulls the new image and restarts beacon.service, which creates a new container from it](images/auto-update-flow.svg)

Your service now follows its tag in the registry, with a rollback if the new image does not start. Together with a health check, the container repairs a hang and picks up fixes without manual work.

## Common pitfalls

> [!WARNING]
> - A container from plain `podman run` is never updated. It must run in a systemd unit.
> - Use the full image name with the registry. A short name such as `beacon:stable` cannot be checked.
> - Pin a moving tag such as `stable`, not a digest. A digest never points to a new image.
> - The timer is off until you enable it; `podman auto-update` alone runs once.
