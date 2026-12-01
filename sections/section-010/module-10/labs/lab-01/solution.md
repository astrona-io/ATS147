---
title: Terminal walkthrough
order: 10
summary: Export bridge-147 with podman kube generate, remove it and create it again with podman kube play.
---
# Export A Pod To Kubernetes YAML And Recreate It — Solution

You solve this lab with three Podman commands. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task.

## Step 1: look at the starting state

List the pod and its containers, and check that the folder does not exist yet:

```sh
podman pod ps
podman ps --pod
ls ~/kube-147
```

The pod `bridge-147` runs with two containers: its infra container and `web`. The last command prints `ls: cannot access '/home/student/kube-147': No such file or directory`. Every check fails at this point. Create the folder:

```sh
mkdir -p ~/kube-147
```

## Step 2: export the pod (check `yaml-saved`)

`podman kube generate` reads the pod from your store and writes it as Kubernetes YAML. `-f` saves it to a file:

```sh
podman kube generate bridge-147 -f ~/kube-147/bridge-147.yaml
cat ~/kube-147/bridge-147.yaml
```

The file holds `kind: Pod`, `name: bridge-147`, a container `name: web` with `image: docker.io/library/nginx:1.30.8-alpine`, and `hostPort: 8147`. The check `yaml-saved` passes.

## Step 3: remove the pod and play the file (check `pod-replayed`)

Remove the original pod. `-f` stops its containers first:

```sh
podman pod rm -f bridge-147
```

Then create the pod again from the file:

```sh
podman kube play ~/kube-147/bridge-147.yaml
podman ps --pod --format '{{.Names}} {{.PodName}} {{.Status}}'
```

Podman prints the IDs of the new pod and container. The container is now called `bridge-147-web`, because `podman kube play` puts the pod name in front of the container name. The check `pod-replayed` passes.

## Step 4: check the web page (check `serves`)

```sh
curl -s http://localhost:8147/ | grep title
```

```text
<title>Welcome to nginx!</title>
```

The port came back from the `hostPort` in the file. The check `serves` passes.

## Step 5: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
