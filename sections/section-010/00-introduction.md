# Toward Kubernetes And Services

So far you have started containers by hand. You typed `podman run`, and the container ran until you stopped it or the machine shut down. A real service must do more: it must start again after a reboot, restart when it stops working, and take a new image version without you logging in. It also helps when the whole setup is written down in a file, so you can store it in Git and run it again on another machine.

This section takes your containers there, on a single Linux machine. You describe a pod in Kubernetes YAML and run it with Podman. You turn containers into systemd services with Quadlet files, so they start at boot. Last, you give a container a health check that restarts it when it fails, and you let Podman update it when a new image arrives in a registry.

## What you will learn

The section moves from a file that describes containers to a service that looks after itself:

- **Podman And Kubernetes YAML.** Export a running pod to Kubernetes YAML with `podman kube generate`, run the file with `podman kube play` and remove everything again with `podman kube down`.
- **Quadlet And systemd.** Write `.container`, `.pod` and `.volume` files, let systemd turn them into user services, and keep a service running after a reboot with lingering.
- **Health Checks And Auto-Update.** Add a health check that restarts a broken container, and update a service to a new image with `podman auto-update`.

## How this section works

Each module has its own playground: a private Fedora Linux virtual machine where you work as the normal user `student`. Start it from the first page of the module and keep it running while you read, because every page has commands to try.

When a page teaches a skill you can be graded on, a lab comes right after it. A lab gives you a short task on a fresh machine and checks your result. Each module ends with a summary and a short quiz, and the course ends with a final quiz.

## By the end of this section

You will be able to:

- export a pod to Kubernetes YAML and recreate it from that file;
- remove everything a YAML file created with one command;
- write a Quadlet `.container` file and run it as a systemd user service;
- group containers in a `.pod` file and give them storage with a `.volume` file;
- keep user services running after a reboot without a login;
- explain why Quadlet replaces `podman generate systemd`;
- add a health check and choose what Podman does when it fails;
- update a container to a new image with `podman auto-update`.
