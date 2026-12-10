# Summary

kind runs a Kubernetes cluster inside containers. Each node of the cluster is one container started from the `kindest/node` image, and Kubernetes runs your pods inside it. The environment variable `KIND_EXPERIMENTAL_PROVIDER=podman` makes kind use Podman instead of Docker. `kind create cluster`, `kind get clusters` and `kind delete cluster` manage clusters, and kind adds a kubectl context named `kind-` followed by the cluster name.

Rootless Podman can run kind once the host is ready. It needs cgroup v2, delegation of the `cpu`, `memory` and `pids` controllers to the user, which systemd 252 and newer give by default, and a few iptables kernel modules. On macOS and Windows, these needs apply to the Linux virtual machine that `podman machine` manages.

The nodes have their own image store, so an image built with Podman does not reach the cluster on its own. `podman save` writes it to an archive, and `kind load image-archive` copies it into every node. A pod then uses it when its tag is not `latest` and its `imagePullPolicy` is `IfNotPresent`.

Key facts to remember:

- A cluster named `kind` has the kubectl context `kind-kind`.
- A missing cgroup delegation shows up as the error about the controllers `[memory, pids, cpu]`.
- Load the image again after every new build.
