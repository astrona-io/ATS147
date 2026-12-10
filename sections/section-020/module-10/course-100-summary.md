# Summary

Quadlet runs containers as systemd services. You write a short unit file in `~/.config/containers/systemd/` for your own user, and the Quadlet generator turns it into a full service unit every time systemd reloads with `systemctl --user daemon-reload`. A `.container` file has a `[Container]` section with keys such as `ContainerName`, `Image` and `PublishPort`, and `beacon.container` becomes `beacon.service`. The generated unit runs `podman run --replace --rm --sdnotify=conmon`, so every start creates a fresh container and conmon tells systemd when it is up.

`podman quadlet list`, `print`, `install` and `rm` manage the files. `podman generate systemd` is deprecated; Quadlet replaces it with files that are short, readable and rebuilt on every reload.

A service starts at boot when its file has `[Install]` with `WantedBy=default.target`. The generator creates the link to the target itself, so `systemctl --user enable` fails and `systemctl --user is-enabled` answers `generated`. Your user instance runs at boot and without a login only when linger is on: `sudo loginctl enable-linger student`, checked with `loginctl show-user student -p Linger`. A check of linger, the unit file, `is-enabled` and `is-active` proves a service comes back after a reboot without rebooting.

A `.volume` file creates a named volume called `systemd-<name>`, and a `.pod` file creates a pod; `PodName=` and `VolumeName=` set other names. A container joins them with `Pod=<name>.pod` and `Volume=<name>.volume:<path>`, and systemd starts the volume and the pod services before the container.

Rootless services stay the default. A service needs root only for something a normal user cannot do, such as opening a port below 1024. Root's Quadlet files go in `/etc/containers/systemd/`, the system instance of systemd reads them on `sudo systemctl daemon-reload`, and `WantedBy=multi-user.target` starts them at boot without linger. Root has its own image store, and its containers show only in `sudo podman ps`.

Key facts to remember:

- Run `systemctl --user daemon-reload` after every change to a Quadlet file.
- `.pod` becomes `<name>-pod.service`; `.volume` becomes `<name>-volume.service`.
- Linger keeps user services running without a login.
- User files use `systemctl --user` and `default.target`; root files use `sudo systemctl` and `multi-user.target`.

<!-- astrona:playground:destroy -->
