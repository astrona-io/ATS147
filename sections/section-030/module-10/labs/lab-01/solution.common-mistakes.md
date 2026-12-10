---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Restart A Web Server When Its Health Check Fails — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it. Health settings cannot be changed on an existing container: remove it with `podman rm -f pulse-147` and run it again.

## Using curl in the health command

Symptom: `healthy-now` fails with "pulse-147 is not healthy", and `podman healthcheck run pulse-147` prints `unhealthy`.

The nginx Alpine image has no `curl`. Use `wget -q -O /dev/null http://127.0.0.1/`.

## No on-failure action

Symptom: `restart-on-failure` fails with "Podman must restart pulse-147 when it turns unhealthy".

The default action is `none`. Add `--health-on-failure restart`.

## Interval or retries left at the default

Symptom: `health-check` fails with "must run every 10s" or "after 2 failures in a row".

The defaults are `30s` and 3. Set `--health-interval 10s` and `--health-retries 2`.

## Checking the published port

Symptom: `health-check` fails with "must request http://127.0.0.1/", or the check reports `unhealthy`.

The health command runs inside the container, where nginx listens on port 80. Use `http://127.0.0.1/`, not `http://localhost:8147/`.
