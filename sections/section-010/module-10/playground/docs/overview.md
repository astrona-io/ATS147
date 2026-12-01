---
learning_objectives:
- Export a pod to Kubernetes YAML, play it and take it down
---
# Playground Guide: Podman And Kubernetes YAML

You work in a shell on a Fedora 45 virtual machine, logged in as `student`. Podman is installed and the image `docker.io/library/nginx:1.30.8-alpine` is in your store. Keep this shell open while you work through the pages of the module.

## Build and export a pod

```sh
podman pod create --name bridge -p 8080:80
podman run -d --pod bridge --name web docker.io/library/nginx:1.30.8-alpine
curl -s http://localhost:8080 | head -4
podman kube generate bridge -f bridge.yaml
cat bridge.yaml
```

## Play and take down

```sh
podman pod rm -f bridge
podman kube play bridge.yaml
podman ps --pod
podman kube play --replace bridge.yaml
podman kube down bridge.yaml
podman pod ps
```

## Common pitfalls

> [!WARNING]
> - `podman kube play` fails while a pod with the same name exists.
> - Containers from `podman kube play` are named `<pod>-<container>`.
