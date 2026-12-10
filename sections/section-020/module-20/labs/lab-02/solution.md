---
title: Terminal walkthrough
order: 10
summary: Write a .kube file with Yaml=, PublishPort=, AutoUpdate= and WantedBy=default.target, reload systemd and start the service.
---
# Run A Kubernetes Pod As A User Service With A Kube Unit — Solution

You solve this lab with one Quadlet file and a few `systemctl --user` commands. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task. The outputs below were captured on a Podman 6.1.0 machine with other names, another port and another user, then changed to match this lab.

## Step 1: look at the starting state

Look at the YAML file:

```sh
cat ~/.config/containers/systemd/beacon-147.yaml
```

The file describes the pod `beacon-147` with the container `web` on container port 80, and no host port. Every check fails at this point, because `beacon-147.kube` does not exist.

## Step 2: write the kube file (check `kube-unit`)

Save this as `~/.config/containers/systemd/beacon-147.kube`:

```ini
[Unit]
Description=beacon-147 pod from Kubernetes YAML

[Kube]
Yaml=beacon-147.yaml
PublishPort=8147:80
AutoUpdate=registry

[Install]
WantedBy=default.target
```

`Yaml=beacon-147.yaml` is relative to the folder of the `.kube` file. The check `kube-unit` passes.

## Step 3: let the generator read the file (check `starts-at-boot`)

```sh
systemctl --user daemon-reload
systemctl --user is-enabled beacon-147.service
```

```text
generated
```

The generator made `beacon-147.service` and linked it to `default.target` because of `WantedBy=default.target`. The check `starts-at-boot` passes.

## Step 4: start the service (check `service-running`)

Start it:

```sh
systemctl --user start beacon-147.service
```

Then check the result:

```sh
systemctl --user is-active beacon-147.service
podman ps --pod --filter pod=beacon-147 --format '{{.Names}} {{.PodName}}'
curl -s http://localhost:8147/ | grep title
```

```text
active
c33ed15638af-infra beacon-147
beacon-147-web beacon-147
<title>Welcome to nginx!</title>
```

The ID in the name of the infra container is different on your machine. The check `service-running` passes.

## Step 5: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
