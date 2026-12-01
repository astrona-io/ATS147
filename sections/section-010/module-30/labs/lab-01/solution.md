---
title: Terminal walkthrough
order: 10
summary: Run pulse-147 with a health check every 10 seconds, 2 retries and a restart when it turns unhealthy.
---
# Restart A Web Server When Its Health Check Fails — Solution

You solve this lab with one `podman run` command. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task.

## Step 1: look at the starting state

```sh
podman ps -a
```

The list is empty. Every check fails at this point.

## Step 2: run the container with a health check (checks `health-check` and `restart-on-failure`)

All three settings belong to the container, so you set them in one command. `--health-cmd` asks nginx for its home page from inside the container, `--health-interval 10s` and `--health-retries 2` set the timing, and `--health-on-failure restart` sets the action:

```sh
podman run -d --name pulse-147 -p 8147:80 \
  --health-cmd 'wget -q -O /dev/null -T 2 http://127.0.0.1/ || exit 1' \
  --health-interval 10s \
  --health-retries 2 \
  --health-timeout 3s \
  --health-on-failure restart \
  docker.io/library/nginx:1.30.8-alpine
```

Then check the settings:

```sh
podman inspect pulse-147 --format '{{json .Config.Healthcheck}} {{.Config.HealthcheckOnFailureAction}}'
```

```text
{"Test":["CMD-SHELL","wget -q -O /dev/null -T 2 http://127.0.0.1/ || exit 1"],"Interval":10000000000,"Timeout":3000000000,"Retries":2} restart
```

The times are in nanoseconds: 10000000000 is 10 seconds. The checks `health-check` and `restart-on-failure` pass.

## Step 3: check the health now (check `healthy-now`)

```sh
podman healthcheck run pulse-147
echo $?
podman inspect pulse-147 --format '{{.State.Health.Status}}'
```

```text
0
healthy
```

The check `healthy-now` passes.

## Step 4: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
