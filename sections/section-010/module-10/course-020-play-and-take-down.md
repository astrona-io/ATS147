# Play And Take Down

A YAML file is only useful when you can turn it back into running containers. `podman kube play` reads a Kubernetes YAML file and creates the pods, containers and volumes it describes. `podman kube down` does the opposite and removes them. Together they let you treat the file as the one place where the pod is defined.

## Remove the pod

To prove that the file holds everything, remove the pod you exported. The `-f` flag stops the running containers first:

```sh
podman pod rm -f bridge
```

```text
8c14248fddcecf16d49f11b0292f4923b67dc4811c3227d4cd6ab449d2965782
```

Podman prints the ID of the pod it removed, and the pod and both of its containers are gone. Only `bridge.yaml` is left.

## Play the file

Now create the pod again from the file:

```sh
podman kube play bridge.yaml
```

```text
Pod:
2a646b4ef7c98bd44a0ccf28b219b943cc423e949bea8888464d96793ad9e790
Container:
4ca4eb607b085f2fbc12ab6931c4feee96f8cde98b930d7b9efcaea788dafc84

```

Podman created one pod and one container, and printed their IDs. The IDs are new, because this is a new pod built from the same settings. The output on this page and below was captured with other names and another port, then changed to match this page; your IDs differ.

Then check the result:

```sh
podman ps --pod --format '{{.Names}} {{.PodName}} {{.Status}}'
curl -s http://localhost:8080 | head -4
```

```text
2a646b4ef7c9-infra bridge Up Less than a second
bridge-web bridge Up Less than a second
<!DOCTYPE html>
<html>
<head>
<title>Welcome to nginx!</title>
```

Look at the container name. You called it `web`, but `podman kube play` named it `bridge-web`: the pod name, a dash and the container name from the file. Podman adds the pod name so that two pods with a container called `web` do not clash. The flag `--no-pod-prefix` turns this off.

## Play the file again

Run the same command a second time, while the pod still runs:

```sh
podman kube play bridge.yaml
```

```text
Error: adding pod to state: name "bridge" is in use: pod already exists
```

`podman kube play` creates objects; it does not change existing ones. After you edit the file, use `--replace`. It removes the pods that the file created earlier, then creates them again:

```sh
podman kube play --replace bridge.yaml
```

```text
Pods stopped:
2a646b4ef7c98bd44a0ccf28b219b943cc423e949bea8888464d96793ad9e790
Pods removed:
2a646b4ef7c98bd44a0ccf28b219b943cc423e949bea8888464d96793ad9e790
Secrets removed:
Volumes removed:
Pod:
b0caf25274a1afaef7eb7afb6b82c6488f74d96152c11fd24339d3305991db15
Container:
9b1977bfc213270e34087309712aa1a17bf34bef876b509cdc96af894fb1c4ae

```

## Take it down

When you no longer need the pod, give the same file to `podman kube down`. It finds every pod the file describes, stops it and removes it:

```sh
podman kube down bridge.yaml
```

```text
Pods stopped:
b0caf25274a1afaef7eb7afb6b82c6488f74d96152c11fd24339d3305991db15
Pods removed:
b0caf25274a1afaef7eb7afb6b82c6488f74d96152c11fd24339d3305991db15
Secrets removed:
Volumes removed:
```

You do not need to remember the pod name or the container names: the file has them. Named volumes stay, so your data survives a `podman kube down`. Add `--force` to remove the volumes as well.

A Kubernetes YAML file can describe more than one pod. It can also hold a PersistentVolumeClaim, which `podman kube play` turns into a Podman named volume, and ConfigMap and Secret objects. The same `play` and `down` commands handle all of them.

You can now build a pod from a file, rebuild it after a change and remove it with one command. What is still open is how to start such a pod when the machine boots, without logging in.

## Common pitfalls

> [!WARNING]
> - `podman kube play` fails when a pod with the same name exists. Use `--replace`, or run `podman kube down` first.
> - Containers from `podman kube play` are named `<pod>-<container>`. Look for `bridge-web`, not `web`.
> - `podman kube down` keeps named volumes. Add `--force` only when you want the data gone.
> - Remove the pod you exported before you play the file, or the name is already in use.
