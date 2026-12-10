# Health And Updates

A service that runs is not always a service that works. A web server can hang while its process is still alive, and a new image can arrive with a bug in it. A good service notices both problems and deals with them without you.

This section gives your container services that care. You add a health check, a small test that Podman runs inside the container, and you choose what happens when it fails. You let Podman update a service when a new image lands in a registry, and roll it back when the new image is broken. Last, you look at the next step: a real Kubernetes cluster that runs on Podman.

## What you will learn

The section moves from a single health check to a service that updates and repairs itself:

- **Health Checks And Auto-Update.** Restart a container when its health check fails, and update a service to a new image with `podman auto-update`.
- **Auto-Update Rollback And Health Actions.** Let systemd restart a broken service, tell systemd a service is ready only when it is healthy, and see Podman roll back an update that fails.
- **Next Step: Kind On Podman.** See how kind runs a small Kubernetes cluster inside Podman containers, and where to go to learn Kubernetes itself.

## How this section works

Most modules have their own playground: a private Fedora Linux virtual machine where you work as the normal user `student`. Start it from the first page of the module and keep it running while you read, because every page has commands to try. The last module is reading only.

When a page teaches a skill you can be graded on, a lab comes right after it. A lab gives you a short task on a fresh machine and checks your result. Each module ends with a summary and a short quiz, and the course ends with a final quiz.

## By the end of this section

You will be able to:

- add a health check and choose what Podman does when it fails;
- update a container to a new image with `podman auto-update`;
- combine a health action with a systemd restart policy;
- mark a service as started only when its health check passes;
- explain how Podman rolls back a failed update;
- describe how kind uses Podman to run Kubernetes nodes.
