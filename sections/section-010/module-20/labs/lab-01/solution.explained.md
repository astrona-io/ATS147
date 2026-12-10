---
title: Why it works
order: 20
summary: How podman kube play turns the Secret, the ConfigMap and the PersistentVolumeClaim into Podman objects, and why --replace keeps the data.
---
# Add A Secret And Roll Out A ConfigMap Change With kube play — Why It Works

This page explains what each step does and which part of Podman does the work.

## The Secret becomes a Podman secret

`podman kube play` reads every object in the file. For the Secret `bridge-147-secret`, it creates a Podman secret with the same name and the driver `file`, which keeps the value in a file in your own container storage. For the `env` entry with `secretKeyRef`, Podman decodes the base64 value and sets `DB_PASSWORD=cargo-147-pass` in the container's configuration. The grader reads that configuration with `podman inspect`, so a wrong base64 value, for example one with a newline from `echo`, fails the check.

## The pod only changes when it is created

A running pod keeps the values it was created with. Editing the file changes nothing in Podman until you play it again, and a plain `podman kube play` refuses because the pod `bridge-147` exists. `--replace` makes `podman kube play` stop and remove the pods the file describes, remove the Podman secrets the file created, and then create everything again from the file. When it creates the pod, Podman writes the keys of the ConfigMap `bridge-147-config` as files into a volume, and nginx serves the new `index.html`.

## The volume survives

The PersistentVolumeClaim `bridge-147-data` is a Podman named volume. `--replace` does not remove named volumes, so the new container mounts the same volume at `/data`, with `token.txt` inside. The lab saved the ID of the first pod and the token when it started. The grader checks that the pod has a new ID, that `bridge-147-web` mounts `bridge-147-data` at `/data`, and that `token.txt` still holds the saved token.
