# Health Actions In A systemd Service

A health check is a command that Podman runs inside a container on a timer. Exit code 0 means healthy, any other code means the check failed. When the failures in a row reach the retries, Podman marks the container `unhealthy` and runs the health action, the setting `HealthOnFailure=` in a Quadlet file. For a container that runs in a systemd unit, the choice of action decides who restarts the container: Podman or systemd.

## Who restarts the container

The health action has four values. `none` is the default and does nothing. `restart` makes Podman restart the same container. `kill` and `stop` end the container, and leave the next step to someone else.

Inside a systemd unit, that someone is systemd. The main process of a Quadlet service is conmon, the small Podman program that watches the container. When the container ends, conmon exits, systemd sees the main process of the unit exit, and the systemd setting `Restart=` decides whether systemd starts the unit again. The Podman documentation gives one rule for this case: do not combine the `restart` action with a restart policy, and inside a systemd unit use `kill` or `stop` so that systemd's restart policy does the work.

There is a good reason for the rule. With `HealthOnFailure=restart`, Podman restarts the container behind the back of systemd: the unit stays `active`, its restart counter stays at 0, and nothing in `systemctl` shows that the service had a problem. With `kill`, systemd records each failure in the journal and counts each restart, and the same `Restart=` setting also covers a container that crashes on its own.

## Write the service

The playground has the image `docker.io/library/nginx:1.30.8-alpine`. The health command asks nginx for its home page with `wget`, because the Alpine image has `wget` but no `curl`. `HealthOnFailure=kill` ends the container when it turns unhealthy, and `Restart=on-failure` in the `[Service]` section tells systemd to start the unit again. Quadlet copies the `[Service]` section into the generated unit as it is.

Save this as `~/.config/containers/systemd/beacon.container`:

```ini
[Unit]
Description=Beacon web server

[Container]
ContainerName=beacon
Image=docker.io/library/nginx:1.30.8-alpine
PublishPort=8080:80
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
systemctl --user start beacon.service
```

Then check the result:

```sh
podman ps --filter name=beacon --format '{{.Names}} {{.Status}}'
systemctl --user show beacon.service -p Type -p Restart
```

```text
beacon Up 1 second (healthy)
Type=notify
Restart=on-failure
```

The outputs on this page were captured with another container name, image name and port, then changed to match this page. `Type=notify` comes from Quadlet: a `.container` unit is a notify service, so systemd waits for a message that says the service is ready before it marks the unit as started.

## Wait for a healthy container

By default, Podman sends that ready message as soon as the container has started. The process may still be loading, or the web site may be broken, and systemd already reports `active`. `Notify=healthy` changes the moment: Podman sends the ready message only when the container turns healthy for the first time. In the generated unit, the key becomes the `podman run` option `--sdnotify=healthy`, and `podman inspect` shows it:

```sh
podman inspect beacon --format '{{.Config.SdNotifyMode}} {{.Config.HealthcheckOnFailureAction}}'
```

```text
healthy kill
```

`Notify=healthy` needs a health check: without `HealthCmd=`, `podman run` stops with `Error: invalid argument: sdnotify policy "healthy" requires a healthcheck to be set`. The start took less than a second here, because Podman runs the first health check as soon as the container starts. A container that never turns healthy keeps `systemctl --user start` waiting until the health action ends the container or the start timeout of systemd runs out, and then systemd marks the start as failed.

## Watch systemd restart a hung server

`kill -STOP` pauses every nginx process inside the container. The processes still exist, so the container still runs, but nginx answers nothing and the health check times out:

```sh
podman exec beacon sh -c 'kill -STOP $(pidof nginx)'
```

Wait about 20 seconds, then look at the unit and the container:

```sh
systemctl --user show beacon.service -p ActiveState -p NRestarts
podman ps --filter name=beacon --format '{{.ID}} {{.Names}} {{.Status}}'
```

```text
ActiveState=active
NRestarts=1
939956c5b2c4 beacon Up 7 seconds (healthy)
```

`NRestarts=1` is the restart counter of systemd, and the container has a new ID. The journal of the unit shows who did what. The lines below are the systemd lines only, with the date, host name and process ID removed:

```sh
journalctl --user -u beacon.service --since -1m --no-pager
```

```text
beacon.service: Main process exited, code=exited, status=137/n/a
beacon.service: Failed with result 'exit-code'.
beacon.service: Scheduled restart job, restart counter is at 1.
Starting beacon.service - Beacon web server...
Started beacon.service - Beacon web server.
```

Podman turned the container `unhealthy` after two failed checks and killed it. conmon exited with status 137, which is 128 plus 9, the number of the `SIGKILL` signal. systemd saw a failed main process, and `Restart=on-failure` made it start the unit again with a new container. `Restart=on-failure` restarts only after an error exit code or a signal.

![Diagram: the health check fails twice, Podman marks the container unhealthy and kills it, conmon exits with 137, systemd sees the failure and starts beacon.service again](images/health-kill-restart.svg)

The service now repairs a hung web server through systemd, and `Notify=healthy` makes `systemctl` wait for a working container before it reports success. The same ready message matters for updates: a start that never turns healthy now fails, and a failed start is what tells `podman auto-update` that a new image is bad.

## Common pitfalls

> [!WARNING]
> - `HealthOnFailure=restart` together with `Restart=` is the combination the Podman documentation warns against. Inside a unit, use `kill`.
> - `Restart=` belongs in the `[Service]` section, not in `[Container]`. In `[Container]`, Quadlet reports `unsupported key 'Restart' in group 'Container'` and generates no unit.
> - `Notify=healthy` without `HealthCmd=` makes the start fail, because `--sdnotify=healthy` requires a health check.
> - After you change the file, run `systemctl --user daemon-reload` and restart the unit; the running container keeps its old settings.
