# Kind On Podman

Many teams run their containers on Kubernetes. Kubernetes is a system that runs containers in pods across a group of machines, called a cluster, and keeps them in the state that YAML files describe. To try a YAML file on Kubernetes, you need a cluster. A test cluster on your own computer is the cheapest one, and kind can build it with Podman.

## What kind starts

kind (Kubernetes IN Docker) is a command-line tool that runs a Kubernetes cluster inside containers. Each machine of the cluster, called a node, is one container. The container runs from a node image, `kindest/node` on Docker Hub, which holds systemd, a container runtime and the Kubernetes programs. Inside the node container, Kubernetes starts the containers of your pods.

![Diagram: Podman runs the node container kind-control-plane from the kindest/node image; inside it, the container runtime of the node runs the containers of the pods](images/kind-node.svg)

The drawing shows the two layers: Podman runs the node container, and the node runs the pods.

kind was first written for Docker, but it also supports Podman. You choose the container engine, which kind calls the provider, with the environment variable `KIND_EXPERIMENTAL_PROVIDER`. The word "experimental" is part of the name: kind marks Podman support as experimental.

Create a cluster with Podman as the provider:

```sh
KIND_EXPERIMENTAL_PROVIDER=podman kind create cluster
```

kind pulls the node image, starts one node container named `kind-control-plane` and sets up Kubernetes inside it. The cluster is called `kind` unless you pass `--name`. kind also adds a context named `kind-kind` to your `kubectl` configuration. kubectl is the command-line client of Kubernetes, and a context tells it which cluster to talk to.

Then check the result:

```sh
kind get clusters
kubectl cluster-info --context kind-kind
podman ps
```

`kind get clusters` lists the clusters by name. `kubectl cluster-info` shows the address of the Kubernetes API server, the program that takes every request to the cluster. `podman ps` shows the node container, because to Podman each node is just a container.

## Several clusters and cleanup

You can run more than one cluster side by side. Each one needs its own name, and each one gets its own context, `kind-` followed by the name:

```sh
KIND_EXPERIMENTAL_PROVIDER=podman kind create cluster --name kind-2
kubectl cluster-info --context kind-kind-2
```

Delete a cluster when you are done. kind removes its node containers and its context:

```sh
kind delete cluster --name kind-2
kind delete cluster
```

Without `--name`, `kind delete cluster` deletes the cluster named `kind`.

## What rootless Podman needs

kind runs with rootless Podman, but the kind documentation lists some steps for the host first. A node container runs systemd and starts its own containers, so it needs more from the Linux kernel than a normal container does.

The host needs Podman 3.0 or newer and cgroup v2. A cgroup (control group) is the Linux feature that limits the CPU, memory and number of processes of a group of programs. Your user must also be allowed to manage the `cpu`, `memory` and `pids` controllers of its own cgroups, which is called delegation. On systemd 252 and newer, delegation is on by default. On older systemd, an administrator turns it on.

Save this as `/etc/systemd/system/user@.service.d/delegate.conf`:

```ini
[Service]
Delegate=yes
```

Then reload systemd with `sudo systemctl daemon-reload` and log in again. If delegation is missing, `kind create cluster` stops with this error from the kind documentation:

```text
running kind with rootless provider requires cgroup controllers [memory, pids, cpu], but they are not available
```

The node containers also need the kernel modules `ip6_tables`, `ip6table_nat`, `ip_tables` and `iptable_nat`. Many Linux systems load them on their own. Where they are missing, an administrator loads them once with `sudo modprobe`.

On macOS and Windows, Podman runs inside a Linux virtual machine that `podman machine` manages. kind then starts its node containers inside that machine, so the machine, not your computer, must meet these needs.

You now know how kind builds a cluster from Podman containers and what a rootless host needs for it. The open question is how the cluster gets your own images, because the nodes do not use the image store of your user.

## Common pitfalls

> [!WARNING]
> - On a machine that has both Docker and Podman, kind picks Docker unless you set `KIND_EXPERIMENTAL_PROVIDER=podman`. Set it every time, so the cluster always lands in Podman.
> - The context name starts with `kind-`: a cluster named `kind` has the context `kind-kind`.
> - The `cgroup controllers [memory, pids, cpu]` error means that delegation is missing on the host, not that the cluster is broken.
