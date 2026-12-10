<p align="center">
  <a href="https://astrona.io/courses/podman">
    <img src="https://astrona.io/courses/podman/domains/ATS147.svg" alt="ATS147: Toward Kubernetes And Services, part of the Podman Fundamentals course on Astrona" width="100%">
  </a>
</p>

# Podman Fundamentals - Toward Kubernetes And Services (ATS147)

Learn to turn pods into Kubernetes YAML with settings, secrets and storage, run containers and whole applications as systemd services with Quadlet, debug them, and keep them healthy with health checks, auto-update and rollback. This course is the sixth domain of Podman Fundamentals, the Astrona training path ATP027, and is 20% of the path. It is an Astrona course, not a certification.

You read how each idea works, try it in your own playground, and then prove it in a graded lab. Take the course on [Astrona](https://astrona.io/courses/podman).

## What you will learn

### Kubernetes YAML

**Podman and Kubernetes YAML.** Export a pod as Kubernetes YAML with `podman kube generate`, recreate it with `podman kube play` and remove it with `podman kube down`.

- From Pod To YAML
- Play And Take Down

**ConfigMaps, Secrets and volumes in kube play.** Pass settings with a ConfigMap, a password with a Secret and lasting data with a PersistentVolumeClaim, and roll out a change with `podman kube play --replace`.

- Settings From A ConfigMap
- Secrets And Lasting Data
- Change And Replace

### Services With Quadlet

**Quadlet and systemd.** Run containers, pods and volumes as systemd user services with Quadlet, start them at boot, keep them running without a login and know when a service must run as root.

- Quadlet Container Units
- Start At Boot
- Pods And Volumes
- Rootful System Services

**More Quadlet unit types.** Describe networks, volumes, images and image builds as units, and run Kubernetes YAML as a service with a `.kube` unit.

- Network And Volume Units
- Image And Build Units
- Kube Units

**Debug Quadlet.** Find out why a unit was not generated or does not start, with the Quadlet dry run, `systemctl status` and `journalctl`.

- Find Generator Errors
- Read Service Failures

### Health And Updates

**Health checks and auto-update.** Restart a container when its health check fails, and update services to a new image with `podman auto-update`.

- Health Checks
- Automatic Updates

**Auto-update rollback and health actions.** Combine health actions with systemd restarts, mark a service ready only when it is healthy, and let Podman roll back an update that fails.

- Health Actions In A systemd Service
- Roll Back A Failed Update

**Next step: kind on Podman.** See how kind runs a Kubernetes cluster in Podman containers, and load your own images into it.

- Kind On Podman
- Load Podman Images Into Kind

## How the course works

- **Reading pages** explain one idea at a time, with real commands and output.
- **Playgrounds** are private, ungraded Fedora Linux virtual machines (QEMU) with SELinux enforcing, for following along as the normal user `student`.
- **Labs** give you a short task in a fresh virtual machine and grade the result.
- **Knowledge checks** close each module with a short quiz, and a final quiz closes the course.

You start playgrounds and labs with the `astrona` CLI. Linux is the default host; on macOS and Windows, Podman runs inside a Linux virtual machine that `podman machine` manages.

## Contributing

Found a mistake or want to improve something? See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Created by Astrona.io. Course content is licensed under [CC BY-NC-SA 4.0](LICENSE-CONTENT), and code under [AGPL v3](LICENSE). See [NOTICE](NOTICE) for details.
