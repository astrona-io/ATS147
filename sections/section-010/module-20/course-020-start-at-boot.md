# Start At Boot

A service that you start by hand is still gone after a reboot. Two things decide whether your container comes back: systemd must know that the service belongs to the boot, and your user's systemd instance must run at boot at all. This page sets up both, and shows how to check them without a reboot.

## Install the service into default.target

A systemd target is a named group of units that start together. `default.target` is the group that your user instance starts when it comes up. The `[Install]` section of a unit says which target wants the unit. Add it to your Quadlet file. Save this as `~/.config/containers/systemd/beacon.container`:

```ini
[Unit]
Description=beacon web server

[Container]
ContainerName=beacon
Image=docker.io/library/nginx:1.30.8-alpine
PublishPort=8080:80

[Install]
WantedBy=default.target
```

Reload systemd so the generator reads the new section:

```sh
systemctl --user daemon-reload
```

Then check the result:

```sh
systemctl --user is-enabled beacon.service
```

```text
generated
```

For a normal unit you would run `systemctl --user enable`, which creates a link from the target to the unit. For a Quadlet unit, the generator reads `WantedBy=` and creates that link itself on every reload. That is why `is-enabled` answers `generated`, and why `enable` fails:

```sh
systemctl --user enable beacon.service
```

```text
Failed to enable unit: Unit /run/user/1001/systemd/generator/beacon.service is transient or generated
```

The path holds your user ID, so yours may differ; this output was captured with another name and user ID, then changed. `is-enabled` answers `generated` for every Quadlet unit, with or without `[Install]`. To see that the service really belongs to the boot, list what `default.target` wants:

```sh
systemctl --user list-dependencies default.target --plain --no-pager | grep beacon
```

The line `beacon.service` shows that the generator linked the service to `default.target`.

## Linger

Your systemd user instance normally starts when you log in and stops when your last session ends. After a reboot, nobody is logged in, so your services would wait until you log in. Linger changes this: with linger on, systemd starts your user instance at boot and keeps it running without a login.

Turning linger on for a user needs root, because it changes what the machine starts at boot:

```sh
sudo loginctl enable-linger student
```

Then check the result:

```sh
loginctl show-user student -p Linger
```

```text
Linger=yes
```

![Diagram: at boot systemd starts the user instance of student because Linger=yes; the user instance starts default.target, which wants beacon.service, which runs the container beacon](images/boot-chain.svg)

## Check the chain without a reboot

You can prove that the service comes back without rebooting. Each link of the chain has its own check: linger is `yes`, the unit is `generated`, `default.target` wants the service, and the service is `active` now:

```sh
loginctl show-user student -p Linger
systemctl --user is-enabled beacon.service
systemctl --user is-active beacon.service
```

`systemctl --user start beacon.service` starts it now, if it is not active yet. On the next boot, systemd starts the user instance, the user instance starts `default.target`, and `default.target` starts `beacon.service`.

Your service now starts at boot and runs without a login. What is still open is how to run several containers together, with storage that outlives them.

## Common pitfalls

> [!WARNING]
> - `systemctl --user enable` does not work on Quadlet units. Use `[Install]` and `WantedBy=default.target` in the file.
> - `is-enabled` says `generated` even without `[Install]`. Check that `default.target` wants the service.
> - Use `default.target` for user services. `multi-user.target` belongs to the system instance, not to your user instance.
> - Without linger, user services stop when you log out and do not start at boot.
