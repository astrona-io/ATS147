---
title: Why it works
order: 20
summary: How podman kube generate and podman kube play turn a pod into a file and back, and how the grader tells the new pod from the old one.
---
# Export A Pod To Kubernetes YAML And Recreate It — Why It Works

This page explains what each command does and which part of Podman does the work.

## generate reads the store

Podman keeps the settings of every pod and container in its database in your rootless store. `podman kube generate bridge-147` reads those settings and writes them in the format of a Kubernetes Pod object: `apiVersion`, `kind`, `metadata` and `spec`. The infra container is left out, because Kubernetes adds its own. The port that you published on the pod appears as `containerPort` and `hostPort` on the container.

## play builds new objects

`podman kube play` reads the file and creates a new pod, a new infra container and one container per entry in `spec.containers`. It pulls no image here, because the nginx image is already in your store. It names each container `<pod>-<container>`, so `web` becomes `bridge-147-web`. The objects are new, so they get new IDs.

## How the check compares

The lab saved the ID of the original pod when it started. The grader checks that a pod `bridge-147` runs with a different ID, that it holds a running container `bridge-147-web`, and that the old container `web` is gone. Then it fetches `http://localhost:8147/` and looks for the nginx welcome page. A pod created by hand with other names fails these checks.
