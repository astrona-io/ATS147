# Health Checks

Podman knows whether the main process of a container runs. It does not know whether that process still does its job. A web server can hang: the process exists, the container shows `Up`, and every request times out. A health check closes this gap. It is a command that Podman runs inside the container on a timer, and its exit code says whether the container is healthy.

## Add a health check

Run the web server `pulse` with a health check. The command asks the server for its home page; `wget` exits with a code other than 0 when the request fails or takes longer than 2 seconds:

```sh
podman run -d --name pulse -p 8080:80 \
  --health-cmd 'wget -q -O /dev/null -T 2 http://127.0.0.1/ || exit 1' \
  --health-interval 5s \
  --health-retries 2 \
  --health-timeout 3s \
  --health-on-failure restart \
  docker.io/library/nginx:1.30.8-alpine
```

Each flag sets one part of the check:

- `--health-cmd` is the command. Exit code 0 means healthy, 1 means unhealthy.
- `--health-interval` is the time between two runs; the default is `30s`.
- `--health-retries` is how many failures in a row turn the container `unhealthy`; the default is 3.
- `--health-timeout` is the longest time one run may take; the default is `30s`.
- `--health-on-failure` is the action when the container turns unhealthy: `none` (the default), `kill`, `restart` or `stop`.

`--health-start-period` gives a slow program time to start before failures count. Podman runs the check with a systemd timer for each container, so the check needs no daemon either.

## Read the health state

After the first run, `podman ps` shows the state next to the status:

```sh
podman ps --format '{{.Names}} {{.Status}}'
```

```text
pulse Up 7 seconds (healthy)
```

The outputs on this page were captured with another name and port, then changed to match this page. You can also run the check at once, without waiting for the timer. `podman healthcheck run` prints nothing and exits with 0 when the check passes:

```sh
podman healthcheck run pulse
echo $?
```

```text
0
```

`podman inspect` shows the settings and the state. `.Config.Healthcheck` holds the command and the timings, `.Config.HealthcheckOnFailureAction` the action, and `.State.Health.Status` the current state.

## Break the server

To see the check at work, make nginx hang. `kill -STOP` pauses every nginx process inside the container, so the processes still exist but answer nothing:

```sh
podman exec pulse sh -c 'kill -STOP $(pidof nginx)'
podman healthcheck run pulse
```

```text
unhealthy
```

The run failed, and `podman healthcheck run` exits with 1. After the second failure in a row, the container turns `unhealthy`, and Podman runs the `restart` action. Watch the events:

```sh
podman events --since 1m --until 0s --filter container=pulse --format '{{.Status}} {{.HealthStatus}}'
```

```text
health_status healthy
health_status unhealthy
died
restart
init
start
health_status healthy
```

The output is shortened: it also has `exec`, `exec_died` and `sync` events. Podman stopped the hung container, started it again, and the first check after the start passed. `podman inspect pulse --format '{{.RestartCount}}'` now prints `1`.

![Diagram: the health check runs every interval; a pass keeps the container healthy; two failures in a row make it unhealthy, and --health-on-failure restart makes Podman restart it, after which it is healthy again](images/health-states.svg)

The restart action restarts the same container. Its files stay, so a restart fixes a hung process, not a deleted file. In a Quadlet file the same settings are the keys `HealthCmd=`, `HealthInterval=`, `HealthRetries=`, `HealthTimeout=` and `HealthOnFailure=`.

Your container now repairs itself when it hangs. What is still open is how to bring a new image version into a running service.

## Common pitfalls

> [!WARNING]
> - The default action is `none`: without `--health-on-failure`, an unhealthy container just stays unhealthy.
> - The health command runs inside the container. Use a tool the image has; the nginx Alpine image has `wget`, not `curl`.
> - Set `--health-timeout`. The default of 30 seconds makes a hung server look healthy for a long time.
> - A restart keeps the container's files. A check that fails because a file is missing keeps failing after the restart.
