---
title: Terminal walkthrough
order: 10
summary: Find the generator errors in beacon-147.container, fix them, free port 8147 and start the user service.
---
# Fix A Quadlet Web Server That Does Not Start — Solution

You solve this lab by reading the messages of the Quadlet generator and of systemd, one problem at a time. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task.

## Step 1: look at the starting state

Try the service and list the Quadlet files:

```sh
systemctl --user start beacon-147.service
podman quadlet list
```

systemd answers `Failed to start beacon-147.service: Unit beacon-147.service not found.`, and `podman quadlet list` shows `beacon-147.container` as `Not loaded`. The generator rejected the file. Run the generator in dry-run mode to see why:

```sh
/usr/lib/systemd/system-generators/podman-system-generator --user --dryrun
```

The generator names one problem in `beacon-147.container` and prints `processing encountered some errors`. Every check fails at this point.

## Step 2: fix the Quadlet file (check `units-generated`)

The file has two mistakes. The key `ContainerNmae` is misspelled, and `Pod=starfleet.pod` names a file that does not exist: the pod file is `starfleet-147.pod`. The generator reports only one of them at a time, so fix both. Save this as `~/.config/containers/systemd/beacon-147.container`:

```ini
[Unit]
Description=beacon-147 web server

[Container]
ContainerName=beacon-147
Image=docker.io/library/nginx:1.30.8-alpine
Pod=starfleet-147.pod

[Install]
WantedBy=default.target
```

Check the file and let the generator read it again:

```sh
systemd-analyze --user --generators=true verify beacon-147.service
systemctl --user daemon-reload
```

`systemd-analyze` prints nothing when the generator accepts the file. The check `units-generated` passes.

## Step 3: free the port and start the service (checks `pod-member` and `service-serving`)

Start the service:

```sh
systemctl --user start beacon-147.service
```

systemd answers `A dependency job for beacon-147.service failed. See 'journalctl -xe' for details.` The dependency is the pod service, so read its log:

```sh
journalctl --user -u starfleet-147-pod.service --no-pager
```

The `Error:` lines from Podman say that port 8147 is already in use. `podman ps` shows the container `probe-147`, started by hand, that holds the port. Remove it, then start the service again:

```sh
podman rm -f probe-147
systemctl --user start beacon-147.service
```

If systemd answers with `Start request repeated too quickly`, run `systemctl --user reset-failed starfleet-147-pod.service` and start the service again. Then check the result:

```sh
systemctl --user is-active starfleet-147-pod.service beacon-147.service
podman ps --pod --format '{{.Names}} {{.PodName}}'
curl -s http://localhost:8147/ | grep title
```

Both services print `active`, `beacon-147` runs in `starfleet-147` next to the pod's infra container, and `curl` prints `<title>Welcome to nginx!</title>`. The checks `pod-member` and `service-serving` pass.

## Step 4: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
