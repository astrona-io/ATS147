<p align="center">
  <a href="https://astrona.io/courses/podman">
    <img src="https://astrona.io/courses/podman/domains/ATS147.svg" alt="ATS147: Toward Kubernetes And Services, part of the Podman Fundamentals course on Astrona" width="100%">
  </a>
</p>

# Podman Fundamentals - Toward Kubernetes And Services (ATS147)

Learn to turn pods into Kubernetes YAML and back, run containers as systemd services with Quadlet, and keep them healthy with health checks and auto-update. This course is the sixth domain of Podman Fundamentals, the Astrona training path ATP027, and is 20% of the path. It is an Astrona course, not a certification.

You read how each idea works, try it in your own playground, and then prove it in a graded lab. Take the course on [Astrona](https://astrona.io/courses/podman).

## What you will learn

**Podman and Kubernetes YAML.** Export a pod as Kubernetes YAML with `podman kube generate`, recreate it with `podman kube play` and remove it with `podman kube down`.

- From Pod To YAML
- Play And Take Down

**Quadlet and systemd.** Run containers, pods and volumes as systemd user services with Quadlet, start them at boot and keep them running without a login.

- Quadlet Container Units
- Start At Boot
- Pods And Volumes

**Health checks and auto-update.** Restart a container when its health check fails, and update services to a new image with `podman auto-update`.

- Health Checks
- Automatic Updates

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
