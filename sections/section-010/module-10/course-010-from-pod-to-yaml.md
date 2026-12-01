# From Pod To YAML

A pod that you create with commands has no record of how you made it. Podman knows every setting, because it stores them, but you cannot hand those settings to a colleague or put them in Git. `podman kube generate` writes them out as a Kubernetes YAML file. YAML is a text format of keys and values, and Kubernetes uses it to describe objects such as pods.

## Build a pod by hand

Start with a pod to export. A pod is a group of containers that share one network namespace, so the containers reach each other on `localhost`. Podman also adds a small infra container to every pod, which holds that namespace open. Create the pod `bridge` and publish port 8080 on the host to port 80 in the pod:

```sh
podman pod create --name bridge -p 8080:80
```

Then run the web server `web` from the nginx image inside the pod:

```sh
podman run -d --pod bridge --name web docker.io/library/nginx:1.30.8-alpine
```

Then check the result:

```sh
podman pod ps --format '{{.Name}} {{.Status}} {{.NumberOfContainers}}'
curl -s http://localhost:8080 | head -4
```

```text
bridge Running 2
<!DOCTYPE html>
<html>
<head>
<title>Welcome to nginx!</title>
```

The pod has two containers: the infra container and `web`. The port flag belongs to the pod, not to the container, because all containers of the pod share the same network.

## Export the pod

`podman kube generate` reads the pod from your container store and prints it as Kubernetes YAML. The `-f` flag writes the result to a file instead of the terminal:

```sh
podman kube generate bridge -f bridge.yaml
```

Then look at the file:

```sh
cat bridge.yaml
```

```yaml
# Save the output of this file and use kubectl create -f to import
# it into Kubernetes.
#
# Created with podman-6.1.0
apiVersion: v1
kind: Pod
metadata:
  annotations:
    io.kubernetes.cri-o.SandboxID/web: cc52fcd1b204f9987036c72b509ef563058465c70c210ea782aa96117b0f4468
  creationTimestamp: "2026-12-01T11:42:34Z"
  labels:
    app: bridge
  name: bridge
spec:
  containers:
  - args:
    - nginx
    - -g
    - daemon off;
    image: docker.io/library/nginx:1.30.8-alpine
    name: web
    ports:
    - containerPort: 80
      hostPort: 8080
```

This output was captured on a Podman 6.1.0 machine with other names and another port; the names and the port here were changed to match this page. Your playground runs Podman 6.1.3, so the comment says `podman-6.1.3`, and the ID and the time differ.

![Diagram: podman kube generate reads the pod bridge from the container store and writes bridge.yaml; podman kube play reads bridge.yaml and creates a new pod bridge with the container bridge-web](images/pod-yaml-roundtrip.svg)

## Read the fields

The file has the same shape as any Kubernetes object. These are the fields that matter here:

- `apiVersion: v1` and `kind: Pod` say which kind of Kubernetes object the file describes.
- `metadata.name` is the pod name, `bridge`. `metadata.labels` adds the label `app: bridge`.
- `spec.containers` lists the containers. The infra container is not in the list, because Kubernetes adds its own.
- Each container has a `name`, an `image` and `args`, the command that runs in the container.
- `ports` maps `containerPort` 80 to `hostPort` 8080, the `-p 8080:80` you gave the pod.

`podman kube generate` can write other kinds too. `-s` (`--service`) adds a Kubernetes Service object, and `-t deployment` (`--type`) writes a Deployment instead of a Pod. A Deployment is a Kubernetes object that keeps a number of copies of a pod running. A Pod is enough for one machine.

You now have the whole pod in one file, and you can read every setting in it. What is still open is how Podman turns the file back into a running pod.

## Common pitfalls

> [!WARNING]
> - `podman kube generate` reads the pod from your own store. Run it as the user who owns the pod, not with `sudo`.
> - Without `-f`, the YAML goes to the terminal. Use `-f` or `>` to keep it.
> - Publish ports on the pod (`podman pod create -p`), not on a container inside it. Podman refuses `-p` on a container that joins a pod.
