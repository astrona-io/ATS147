# More Quadlet Unit Types

A `.container` file is enough for one container that uses a pulled image and default storage. A real service needs more: its own network with a fixed address range, a named volume, an image that you build on the machine, or a whole application that already exists as Kubernetes YAML. Quadlet has a file type for each of these, and the Quadlet generator starts them in the right order.

This module writes `.network`, `.volume`, `.image`, `.build` and `.kube` files and connects them to containers, all as services of your own user.

## What you will learn

After this module, you can:

- create a network with a `.network` file and a named volume with a `.volume` file, and set their names, subnet and labels;
- attach a container to them with `Network=<name>.network` and `Volume=<name>.volume:<path>`;
- pull an image with a `.image` file and build one with a `.build` file, and use them with `Image=<name>.image` and `Image=<name>.build`;
- run a Kubernetes YAML file as a service with a `.kube` file, with `Yaml=`, `PublishPort=` and `AutoUpdate=`;
- read which service each file becomes and which services systemd starts first.

## How the module is laid out

You start with **Network And Volume Units**, where a web server gets its own network and storage. **Image And Build Units** then builds the image for that web server on the machine, and a graded lab follows right after it. **Kube Units** ends the module by running a pod from a Kubernetes YAML file as a service, with a second graded lab.

## Before you start

You should know how to write a `.container` file in `~/.config/containers/systemd/`, run `systemctl --user daemon-reload` and start the service. You should also know what a Containerfile, a Podman network and a named volume are, and how a Kubernetes YAML file describes a pod.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux turned on and Podman 6.1.3 installed. You are logged in as `student`, a normal user with a running systemd user session that linger keeps alive. The images `docker.io/library/nginx:1.30.8-alpine` and `docker.io/library/busybox:1.37.0` are already stored for `student`. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
