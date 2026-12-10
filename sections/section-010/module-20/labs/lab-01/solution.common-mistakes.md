---
title: Common mistakes
order: 30
summary: The mistakes the checks reject, with the symptom and the fix for each.
---
# Add A Secret And Roll Out A ConfigMap Change With kube play — Common Mistakes

These are the mistakes that make a check fail, with what you see and how to fix it.

## Editing the file without playing it

Symptom: `secret-env` fails with "The Podman secret bridge-147-secret does not exist", or `page-v2` fails with "Port 8147 still serves the old page".

The running pod keeps its old settings. Run `podman kube play --replace ~/kube-147/bridge-147.yaml` after every change.

## Playing the file without --replace

Symptom: `podman kube play` prints `Error: adding pod to state: name "bridge-147" is in use: pod already exists`, and `data-kept` fails with "bridge-147 is still the original pod".

Add `--replace`, so Podman removes the old pod before it creates the new one.

## A newline in the password

Symptom: `secret-env` fails with "bridge-147-web has no DB_PASSWORD=cargo-147-pass".

`echo 'cargo-147-pass' | base64` encodes a newline as well and gives `Y2FyZ28tMTQ3LXBhc3MK`. Use `printf 'cargo-147-pass' | base64`, which gives `Y2FyZ28tMTQ3LXBhc3M=`, and replace the pod.

## Removing the data

Symptom: `data-kept` fails with "The volume bridge-147-data no longer holds token.txt".

`podman kube down --force` or `podman volume rm bridge-147-data` deleted the volume and its data. The token cannot come back; restart the lab and roll out the change with `podman kube play --replace`.

