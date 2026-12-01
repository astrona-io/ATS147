---
learning_objectives:
- Restart unhealthy containers and update services with podman auto-update
---
# Playground Guide: Health Checks And Auto-Update

You work in a shell on a Fedora 45 virtual machine, logged in as `student`. Podman is installed, linger is on, the image `docker.io/library/nginx:1.30.8-alpine` is in your store, and an image registry answers on `localhost:5000`. Keep this shell open while you work through the pages of the module.

## A health check that restarts

Run a web server with a health check:

```sh
podman run -d --name pulse -p 8080:80 \
  --health-cmd 'wget -q -O /dev/null -T 2 http://127.0.0.1/ || exit 1' \
  --health-interval 5s --health-retries 2 --health-timeout 3s \
  --health-on-failure restart \
  docker.io/library/nginx:1.30.8-alpine
```

Make nginx hang and watch Podman restart it:

```sh
podman exec pulse sh -c 'kill -STOP $(pidof nginx)'
podman healthcheck run pulse
podman inspect pulse --format '{{.RestartCount}} {{.State.Health.Status}}'
```

## An automatic update

Push the image to the registry as `localhost:5000/beacon:stable`, write `~/.config/containers/systemd/beacon.container` with `Image=localhost:5000/beacon:stable`, `PublishPort=8080:80` and `AutoUpdate=registry`, then start it. Remove `pulse` first, because it uses port 8080:

```sh
podman rm -f pulse
podman tag docker.io/library/nginx:1.30.8-alpine localhost:5000/beacon:stable
podman push localhost:5000/beacon:stable
systemctl --user daemon-reload
systemctl --user start beacon.service
podman auto-update --dry-run
```

Build and push a new image under the same tag, then run `podman auto-update` and check `curl -s http://localhost:8080/`.

## Common pitfalls

> [!WARNING]
> - The nginx Alpine image has `wget`, not `curl`, for the health command.
> - `podman auto-update` only updates containers that run in a systemd unit.
