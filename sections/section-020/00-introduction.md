# Services With Quadlet

A container you start by hand stops when the machine reboots, and nobody starts it again. A service must come back on its own. On Linux, the program that starts and watches services is systemd. Quadlet lets systemd run your containers the same way it runs any other service.

With Quadlet you write a short text file that describes a container, a pod, a network, a volume or an image. systemd reads the file and turns it into a normal service. This section shows you how to write these files, how to run them for your own user and for the whole machine, and what to do when a service does not start.

## What you will learn

The section moves from a first container service to a full set of units and the tools to fix them:

- **Quadlet And systemd.** Write `.container`, `.pod` and `.volume` files, let systemd turn them into user services, keep a service running after a reboot with lingering, and know when a service must run as root.
- **More Quadlet Unit Types.** Describe networks, volumes, images and image builds as units, and run a Kubernetes YAML file as a service with a `.kube` file.
- **Debug Quadlet.** Find out why a unit was not created or does not start, with the Quadlet dry run, `systemctl status` and `journalctl`.

## How this section works

Each module has its own playground: a private Fedora Linux virtual machine where you work as the normal user `student`. Start it from the first page of the module and keep it running while you read, because every page has commands to try.

When a page teaches a skill you can be graded on, a lab comes right after it. A lab gives you a short task on a fresh machine and checks your result. Each module ends with a summary and a short quiz.

## By the end of this section

You will be able to:

- write a Quadlet `.container` file and run it as a systemd user service;
- group containers in a `.pod` file and give them storage with a `.volume` file;
- keep user services running after a reboot without a login;
- explain why Quadlet replaces `podman generate systemd`;
- place a system service for root and say when root is needed;
- connect `.network`, `.volume`, `.build`, `.image` and `.kube` units to each other;
- read Quadlet and systemd errors and fix a unit that does not start.
