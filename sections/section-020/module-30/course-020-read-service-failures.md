# Read Service Failures

A Quadlet file can be correct and the service can still fail. The generator wrote the unit, systemd ran the `podman run` command in it, and Podman stopped with an error. Now the problem is in the machine, not in the file: a port that another program holds, a pod that cannot start, an image that Podman cannot find. This page reads the state and the log of such a service and fixes it.

## A port that is already taken

Port publishing connects a port on the host to a port in the container. Only one program can hold a host port at a time. Start a container by hand that takes port 8080 first:

```sh
podman run -d --name probe -p 8080:80 docker.io/library/nginx:1.30.8-alpine
```

Save this as `~/.config/containers/systemd/beacon.container`:

```ini
[Unit]
Description=beacon web server

[Container]
ContainerName=beacon
Image=docker.io/library/nginx:1.30.8-alpine
PublishPort=8080:80
```

Reload systemd and start the service:

```sh
systemctl --user daemon-reload
systemctl --user start beacon.service
```

```text
Job for beacon.service failed because the control process exited with error code.
See "systemctl --user status beacon.service" and "journalctl --user -xeu beacon.service" for details.
```

The outputs on this page were captured on a Podman 6.1.0 machine with other names, another port and another user, then changed to match this page. This message is different from `Unit beacon.service not found.`: the unit exists, so the generator accepted the file. systemd ran the service, and the service failed.

## Read the state and the log

`systemctl --user status` shows what systemd knows about the service: where the unit came from, its state, and the exit status of each process it ran:

```sh
systemctl --user status beacon.service --no-pager
```

```text
× beacon.service - beacon web server
     Loaded: loaded (/home/student/.config/containers/systemd/beacon.container; generated)
     Active: failed (Result: exit-code) since Thu 2026-12-10 08:28:28 CET; 1s ago
    Process: 3379639 ExecStart=/usr/bin/podman run --name beacon --replace --rm --cgroups=split --sdnotify=conmon -d --publish 8080:80 docker.io/library/nginx:1.30.8-alpine (code=exited, status=126)
   Main PID: 3379639 (code=exited, status=126)
```

The output is shortened; it also shows drop-in files, the memory use and the last log lines. `Loaded: ... generated` tells you that the generator made the unit. `Active: failed` and `status=126` tell you that the `podman run` command in `ExecStart` ended with an error. The status does not say which error, so the next step is the log.

`journalctl --user -u beacon.service` prints the journal lines of one unit. systemd writes its own lines there, and the generated unit sends the output of `podman run` to the same place, under the name of the service:

```sh
journalctl --user -u beacon.service --no-pager
```

```text
Dec 10 08:28:28 localhost.localdomain systemd[1197]: Starting beacon.service - beacon web server...
Dec 10 08:28:28 localhost.localdomain systemd[1197]: beacon.service: Main process exited, code=exited, status=126/n/a
Dec 10 08:28:28 localhost.localdomain systemd[1197]: beacon.service: Failed with result 'exit-code'.
Dec 10 08:28:28 localhost.localdomain systemd[1197]: Failed to start beacon.service - beacon web server.
```

The output is shortened: it also holds the lines that Podman writes when it creates and removes the container, and one line from `beacon` that starts with `Error:`. That line is Podman's own message. For this failure it says that port 8080 is already in use. The hint that systemd printed, `journalctl --user -xeu beacon.service`, gives the same lines: `-x` adds explanation texts, `-e` jumps to the end, and `-u` picks the unit. Add `--since "10 minutes ago"` to skip older attempts.

The fix is to free the port or to choose another one. The container `probe` is not needed, so remove it and start the service again:

```sh
podman rm -f probe
systemctl --user start beacon.service
systemctl --user is-active beacon.service
```

```text
probe
active
```

## A pod that does not start

A container in a pod depends on the pod service. When the pod cannot start, systemd does not even try the container, and the message changes. Move `beacon` into a pod. Save this as `~/.config/containers/systemd/starfleet.pod`:

```ini
[Pod]
PodName=starfleet
PublishPort=8080:80
```

In `beacon.container`, replace the line `PublishPort=8080:80` with `Pod=starfleet.pod`, because the pod now publishes the port. Then stop the service, give the port back to a `probe` container that you start by hand, reload systemd and start the container service:

```sh
systemctl --user stop beacon.service
podman run -d --name probe -p 8080:80 docker.io/library/nginx:1.30.8-alpine
systemctl --user daemon-reload
systemctl --user start beacon.service
```

```text
A dependency job for beacon.service failed. See 'journalctl -xe' for details.
```

The output is shortened to the last line; `podman run` also prints the ID of `probe`. A dependency job is the start of another unit that this unit needs. Here it is `starfleet-pod.service`, so read its log, not the log of `beacon.service`. The generated pod unit has `Restart=on-failure`, so systemd tries the pod again a few times. When the tries come too fast, systemd gives up:

```sh
journalctl --user -u starfleet-pod.service --no-pager -n 3 -o cat
```

```text
starfleet-pod.service: Start request repeated too quickly.
starfleet-pod.service: Failed with result 'exit-code'.
Failed to start starfleet-pod.service.
```

`-n 3` keeps the last three lines and `-o cat` hides the time stamps. Further up in the same log, the `Error:` lines of Podman name the taken port. After `Start request repeated too quickly.`, systemd refuses new starts for a short time, even when you fixed the cause. `systemctl --user reset-failed` clears the failed state, so the next start counts again:

```sh
podman rm -f probe
systemctl --user reset-failed starfleet-pod.service
systemctl --user start beacon.service
systemctl --user is-active starfleet-pod.service beacon.service
```

```text
probe
active
active
```

You can now tell the two kinds of failure apart and read each one: `not found` sends you to the generator, a failed job sends you to `systemctl status` and to the log of the unit that failed first. What is still open is practice on a machine where several mistakes are waiting at once.

## Common pitfalls

> [!WARNING]
> - "A dependency job failed" means another unit failed. Read the log of that unit, often `<name>-pod.service`.
> - After "Start request repeated too quickly", run `systemctl --user reset-failed <unit>` before you start again.
> - A container that you started by hand with `podman run` is not managed by systemd, but it still holds its ports.
> - Use the full image name in `Image=`. A service has no terminal, so Podman cannot ask which registry a short name belongs to; the course Containers And Images (ATS143) explains short names.
