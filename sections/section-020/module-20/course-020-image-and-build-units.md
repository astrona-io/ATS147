# Image And Build Units

A `.container` file with `Image=docker.io/library/nginx:1.30.8-alpine` pulls the image when the container starts, if it is not in your store yet. That works, but the pull happens inside the start of the container service, and an image that you build yourself has no registry to pull from at all. Quadlet has two file types for this: a `.image` file pulls an image as its own service, and a `.build` file builds an image from a Containerfile as its own service.

## The image file

The `[Image]` section of a `.image` file holds the settings of `podman image pull`. Save this as `~/.config/containers/systemd/nginx.image`:

```ini
[Image]
Image=docker.io/library/nginx:1.30.8-alpine
Policy=missing
```

`Image` names the image to pull. `Policy` sets the pull policy: `missing` pulls only when the image is not in the store yet, and `always` checks the registry on every start. The file becomes `nginx-image.service`, a one-shot service. Reload systemd and look at its command:

```sh
systemctl --user daemon-reload
systemctl --user cat nginx-image.service | grep -E 'ExecStart|Type|RemainAfterExit'
```

```text
ExecStart=/usr/bin/podman image pull --policy missing docker.io/library/nginx:1.30.8-alpine
Type=oneshot
RemainAfterExit=yes
```

The outputs on this page were captured on a Podman 6.1.0 machine with other names, another port and another user, then changed to match this page. A container uses the image by naming the file: `Image=nginx.image`. The generator then adds `Requires=nginx-image.service` and `After=nginx-image.service` to the container service and puts the real image name into `podman run`. The pull is now a separate step that systemd runs and logs before the container starts.

## The build file

A `.build` file runs `podman build`. It needs two things: the name of the image it makes, set with `ImageTag=`, and the Containerfile and build context. The build context is the folder whose files `COPY` lines in the Containerfile can read. Keep the Containerfile and its files in their own folder, not in the Quadlet folder. This page uses `~/bridge-site/`, which holds a `Containerfile`:

```text
FROM docker.io/library/nginx:1.30.8-alpine
COPY index.html /usr/share/nginx/html/index.html
```

and an `index.html` with the line `<h1>bridge status page</h1>`. Save this as `~/.config/containers/systemd/bridge.build`:

```ini
[Build]
ImageTag=localhost/bridge:1.0
File=/home/student/bridge-site/Containerfile
SetWorkingDirectory=file
```

`ImageTag` is the name and tag of the new image, the same as `--tag`. `File` is the path of the Containerfile, the same as `--file`; write the full path, because a unit file has no `~` and no shell variables. `SetWorkingDirectory` sets the folder that `podman build` runs in, and that folder is the build context. The value `file` means the folder of the Containerfile. The value `unit` means the folder of the `.build` file itself, which here would be the Quadlet folder, where `index.html` does not exist.

Reload systemd and look at the command:

```sh
systemctl --user daemon-reload
systemctl --user cat bridge-build.service | grep -E 'WorkingDirectory|ExecStart|Type'
```

```text
WorkingDirectory=/home/student/bridge-site
ExecStart=/usr/bin/podman build --tag localhost/bridge:1.0 --file /home/student/bridge-site/Containerfile
Type=oneshot
```

The file became `bridge-build.service`. systemd runs `podman build` in `/home/student/bridge-site`, so the `COPY` line finds `index.html`. Unlike the image and network services, the build service has no `RemainAfterExit=yes`: after a good build it shows as `inactive (dead)`, and that is normal.

## Use the built image

A container uses the built image by naming the `.build` file. Change the `Image=` line in `~/.config/containers/systemd/bridge.container` so the file reads:

```ini
[Container]
ContainerName=bridge
Image=bridge.build
Network=starfleet.network
Volume=cargo.volume:/data
PublishPort=8080:80
```

Start it:

```sh
systemctl --user daemon-reload
systemctl --user restart bridge.service
```

Then check the result:

```sh
podman inspect bridge --format '{{.ImageName}}'
curl -s http://localhost:8080/
podman quadlet list
```

```text
localhost/bridge:1.0
<h1>bridge status page</h1>
NAME               UNIT NAME                  PATH ON DISK                                               STATUS          APPLICATION  POD
bridge.build       bridge-build.service       /home/student/.config/containers/systemd/bridge.build       inactive/dead
bridge.container   bridge.service             /home/student/.config/containers/systemd/bridge.container   active/running
cargo.volume       cargo-volume.service       /home/student/.config/containers/systemd/cargo.volume       active/exited
nginx.image        nginx-image.service        /home/student/.config/containers/systemd/nginx.image        active/exited
starfleet.network  starfleet-network.service  /home/student/.config/containers/systemd/starfleet.network  active/exited
```

The `podman quadlet list` output is shortened to the files of this page, and its columns are lined up again after the names changed. systemd ran `bridge-build.service` first, because `bridge.service` requires it; then `podman run` started the container from `localhost/bridge:1.0`. The base image was already in the store, so the build needed no registry.

![Diagram: bridge.container names bridge.build with Image=; bridge-build.service runs podman build in the folder of the Containerfile and tags localhost/bridge:1.0; then bridge.service runs podman run with that image](images/build-unit.svg)

The build service runs on every start of `bridge.service`. Podman reuses its build cache, so an unchanged Containerfile builds fast, and a changed one gives a new image at the next restart. You can now pull and build the images of your services under systemd. What is still open is an application that already exists as Kubernetes YAML, with more than one container in a pod.

## Common pitfalls

> [!WARNING]
> - Write `Image=bridge.build`, not `Image=localhost/bridge:1.0`. Only the file name makes systemd run the build first.
> - Use a full path in `File=`. `~` and `$HOME` do not work in a unit file.
> - With `SetWorkingDirectory=unit`, the build context is the Quadlet folder, and `COPY` fails with `no such file or directory`.
> - A build service that shows `inactive (dead)` after a good build is normal. Read `journalctl --user -u bridge-build.service` only when the container service fails to start.
