# Next Step: Kind On Podman

Podman runs containers and pods on one machine. Kubernetes runs them across many machines, and the YAML files that `podman kube play` reads are Kubernetes files. kind is a tool that runs a small Kubernetes cluster inside containers, and it can use Podman to do that. This module shows how to point kind at Podman, so you can try your YAML files on a real cluster without a second container engine.

## What you will learn

- What kind is, and what a kind node is.
- How to create, list and delete a kind cluster with Podman as the provider.
- What a rootless Podman host needs before kind can start a cluster.
- How to give a cluster an image you built with Podman.

## How the module is laid out

The module is reading only. **Kind On Podman** explains what kind starts, how to select Podman, and what rootless Podman needs. **Load Podman Images Into Kind** shows how an image you built with `podman build` reaches the nodes of the cluster. A summary closes the module.

## Before you start

You need to know how to build an image with `podman build`, and how a pod and a Kubernetes YAML file look. This module has no playground. A kind cluster needs a node image of about one gigabyte and the `kind` and `kubectl` programs, which the course machine does not have. Run the commands on your own Linux machine if you want to try them.
