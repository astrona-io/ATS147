---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Export A Pod To Kubernetes YAML And Recreate It — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it.

## Playing the file while the pod still exists

Symptom: `podman kube play` prints `Error: adding pod to state: name "bridge-147" is in use: pod already exists`.

Remove the pod first with `podman pod rm -f bridge-147`, or run `podman kube play --replace` with the file.

## Exporting only the container

Symptom: `podman kube generate web` prints `Error: container ... is associated with pod ...: use generate on the pod itself`, and `yaml-saved` fails.

A container inside a pod cannot be exported on its own. Export the pod: `podman kube generate bridge-147`.

## The file in the wrong place

Symptom: `yaml-saved` fails with "Missing file ~/kube-147/bridge-147.yaml".

Without `-f`, the YAML goes to the terminal. Save it with `-f ~/kube-147/bridge-147.yaml`.

## Using sudo

Symptom: `pod-replayed` fails although `podman kube play` worked.

`sudo podman kube play` creates the pod in root's store. Remove it with `sudo podman kube down`, then play the file again as `student`.

## Building the pod again by hand

Symptom: `pod-replayed` fails with "The container bridge-147-web does not exist".

A pod created with `podman pod create` and `podman run --name web` has the old names. Remove it and create it with `podman kube play`.
