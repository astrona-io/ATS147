---
title: Why it works
order: 20
summary: Which part of Podman runs the health check, counts the failures and restarts the container.
---
# Restart A Web Server When Its Health Check Fails — Why It Works

This page explains which component does each part of the work.

## Podman stores the check with the container

`podman run` saves the health settings in the container configuration: the command as `CMD-SHELL`, the interval, the timeout and the retries, plus the on-failure action `restart`. The grader reads exactly these fields with `podman inspect`.

## A systemd timer runs the check

Podman has no daemon, so it creates a systemd timer in your user session for each container with a health check. Every 10 seconds the timer runs `podman healthcheck run pulse-147`, which runs the `wget` command inside the container. Linger keeps your user session, and so the timer, running without a login.

## Podman counts and acts

Each failure raises the failing streak; a pass resets it to 0. When the streak reaches 2, Podman sets the state to `unhealthy` and runs the action: it restarts the container. The first check after the restart passes, and the state goes back to `healthy`.
