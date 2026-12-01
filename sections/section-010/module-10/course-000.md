# Podman And Kubernetes YAML

A pod that you built with a row of `podman pod create` and `podman run` commands lives only in your container store. When you remove it, the setup is gone, and to build it again you must remember every flag. Kubernetes solved this problem with YAML files that describe pods. Podman reads and writes the same format, so one file can describe your pod on a laptop, on a server and later in a Kubernetes cluster.

This module exports a running pod to a Kubernetes YAML file, removes the pod and builds it again from the file. Then it removes everything that the file created with one command.

## What you will learn

After this module, you can:

- export a pod and its containers to Kubernetes YAML with `podman kube generate`;
- read the main fields of the generated file: `kind`, `metadata`, `spec.containers`, `image` and `ports`;
- create the pod again from the file with `podman kube play`, and replace it with `--replace`;
- remove the pod and its containers with `podman kube down`;
- explain how `podman kube play` names the containers it creates.

## How the module is laid out

You start with **From Pod To YAML**, where you build a small pod by hand and save it as a file. **Play And Take Down** then runs that file, replaces the pod and removes it again. A graded lab follows right after it.

## Before you start

You should know how to run a container with `podman run`, publish a port with `-p`, and list containers with `podman ps`. A pod is a group of containers that share one network namespace, so they reach each other on `localhost`. You do not need Kubernetes, and you do not need a cluster.

## Your playground

Your playground is a Fedora Linux 45 virtual machine with SELinux turned on and Podman 6.1.3 installed. You are logged in as `student`, a normal user. The image `docker.io/library/nginx:1.30.8-alpine` is already stored for `student`. Start your playground now and keep it running while you read:

<!-- astrona:playground -->
