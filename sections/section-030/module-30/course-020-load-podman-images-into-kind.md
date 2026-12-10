# Load Podman Images Into Kind

An image you build with `podman build` lives in your Podman image store. The nodes of a kind cluster do not read that store: each node container has its own container runtime and its own image store. A pod that uses your image would try to pull it from a registry and fail. This part shows how to copy the image into the nodes.

## Save the image to a file

kind can load an image archive, a single file that holds an image with all its layers. `podman save` writes that file. The example uses an image named `localhost/beacon:1.0`, built from a Containerfile that starts `FROM docker.io/library/nginx:1.30.8-alpine`, so the container keeps running.

```sh
podman build -t localhost/beacon:1.0 .
podman save -o beacon.tar localhost/beacon:1.0
```

## Load the archive into the cluster

`kind load image-archive` copies the archive into every node of the cluster and imports it into the node's image store:

```sh
kind load image-archive beacon.tar
```

For a cluster with another name, add `--name`, for example `kind load image-archive beacon.tar --name kind-2`. kind also has `kind load docker-image`, which reads the image straight from the Docker image store. The archive works with any engine that can write one, so it is the safe path with Podman.

## Use the image in a pod

A pod now finds the image in the node's store, as long as Kubernetes does not try to pull it first. The `imagePullPolicy` field of a container says when Kubernetes pulls the image. With `IfNotPresent`, it uses the loaded image and pulls only when the image is missing.

Save this as `beacon.yaml`:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: beacon
spec:
  containers:
  - name: web
    image: localhost/beacon:1.0
    imagePullPolicy: IfNotPresent
```

Start it:

```sh
kubectl apply -f beacon.yaml --context kind-kind
```

Then check the result:

```sh
kubectl get pod beacon --context kind-kind
```

The pod should reach the status `Running`. The same file also runs with `podman kube play beacon.yaml` on your own machine, which makes it a short path from Podman to Kubernetes.

You now know how to move an image from Podman into a kind cluster and run it in a pod. The next step is Kubernetes itself: Deployments, Services and the rest of the objects that a cluster manages, which the Kubernetes Fundamentals course teaches.

## Common pitfalls

> [!WARNING]
> - Do not tag a loaded image `latest`. For the tag `latest`, Kubernetes pulls the image by default, so it ignores the loaded copy and fails to pull it.
> - Load the image again after each new build. The nodes keep the old copy until you do.
> - `kind load` loads into the cluster named `kind` unless you pass `--name`.
