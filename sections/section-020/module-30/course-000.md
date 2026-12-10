# Debug Quadlet

A Quadlet file can fail in two places. The Quadlet generator can reject the file, so systemd never gets a service at all. Or systemd gets the service, but Podman cannot start the container. Each place has its own tools and its own messages, and the first step of every fix is to know which place failed.

This module breaks Quadlet files on purpose and fixes them. You read the generator's own error messages, then the state and the log of a service that does not start.

## What you will learn

After this module, you can:

- tell a file that the generator rejected from a service that fails to start;
- run the Quadlet generator in dry-run mode to see its errors and the units it would write;
- check one unit with `systemd-analyze --user --generators=true verify`;
- find generator errors in the journal of your user;
- read `systemctl --user status` and `journalctl --user -u` for a failed service;
- fix a misspelled key, a missing `.pod` or `.volume` file, and a port that another container already holds;
- clear a service that systemd stopped retrying with `systemctl --user reset-failed`.

## How the module is laid out

You start with **Find Generator Errors**, where a service is "not found" because the generator rejected its file. **Read Service Failures** then follows a service that exists but does not start, and a graded troubleshooting lab follows right after it.

## Before you start

You should know how to write a `.container` file and a `.pod` file in `~/.config/containers/systemd/`, and how to start the service with `systemctl --user daemon-reload` and `systemctl --user start`. You should also know that a `.pod` file becomes a service called `<name>-pod.service`.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux turned on and Podman 6.1.3 installed. You are logged in as `student`, a normal user with a running systemd user session. The image `docker.io/library/nginx:1.30.8-alpine` is already stored for `student`. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
