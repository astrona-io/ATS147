# Quadlet And systemd

A container that you start with `podman run -d` keeps running only until the machine shuts down. Podman has no daemon that starts it again after a reboot. On Linux, the program that starts services at boot is systemd, so the clean way to keep a container running is to make it a systemd service. Quadlet is the part of Podman that does this: you describe the container in a small unit file, and systemd runs it like any other service.

This module writes Quadlet files for a container, a pod and a volume, runs them as services of your own user, and makes them start at boot without a login. It ends with the few cases where a service must run as root instead.

## What you will learn

After this module, you can:

- write a `.container` file in `~/.config/containers/systemd/` and start it with `systemctl --user`;
- explain what the Quadlet generator does on `systemctl --user daemon-reload`;
- list, print, install and remove Quadlet files with `podman quadlet`;
- start a service at boot with `[Install]` and `WantedBy=default.target`, and keep user services running with linger;
- group containers with a `.pod` file and give them storage with a `.volume` file;
- explain why Quadlet replaces the deprecated `podman generate systemd`;
- run a rootful Quadlet service from `/etc/containers/systemd/` with `sudo systemctl` and `WantedBy=multi-user.target`, and say when root is needed.

## How the module is laid out

You start with **Quadlet Container Units**, where you turn a web server into a user service. **Start At Boot** then makes that service start when the machine boots, and a graded lab follows right after it. **Pods And Volumes** adds the pod and volume file types. **Rootful System Services** ends the module with services that the system instance of systemd runs as root.

## Before you start

You should know how to run a container with `podman run`, publish a port with `-p` and read logs with `podman logs`. You should also know how to create and edit a text file in your home directory. You do not need to know how to write a systemd unit by hand.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux turned on and Podman 6.1.3 installed. You are logged in as `student`, a normal user with a running systemd user session. The image `docker.io/library/nginx:1.30.8-alpine` is already stored for `student`. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
