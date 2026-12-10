# Settings From A ConfigMap

The same container image often runs in different places with different settings: a test mode on a laptop, a production mode on a server, another start page for each team. If the settings live inside the pod definition, you must edit the pod for every change. A ConfigMap keeps them apart. A ConfigMap is a Kubernetes object that holds settings as key and value pairs, and a pod reads those values as environment variables or as files.

## A ConfigMap and a pod in one file

One YAML file can hold several objects, separated by a line with only `---`. The file below holds a ConfigMap called `bridge-config` and the pod `bridge`. The ConfigMap has two keys: `MODE`, a short setting, and `index.html`, a whole web page. The `|` after `index.html:` tells YAML that the lines below it are one block of text.

Save this as `bridge.yaml`:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: bridge-config
data:
  MODE: production
  index.html: |
    <h1>bridge v1</h1>
---
apiVersion: v1
kind: Pod
metadata:
  name: bridge
spec:
  containers:
  - name: web
    image: docker.io/library/nginx:1.30.8-alpine
    ports:
    - containerPort: 80
      hostPort: 8080
    env:
    - name: MODE
      valueFrom:
        configMapKeyRef:
          name: bridge-config
          key: MODE
    volumeMounts:
    - name: site
      mountPath: /usr/share/nginx/html
  volumes:
  - name: site
    configMap:
      name: bridge-config
      items:
      - key: index.html
        path: index.html
```

The pod uses the ConfigMap in two ways. Under `env`, the entry `configMapKeyRef` sets the environment variable `MODE` to the value of the key `MODE`. Under `volumes`, the volume `site` comes from the ConfigMap; `items` picks only the key `index.html` and writes it as the file `index.html`. The `volumeMounts` entry then places that volume at `/usr/share/nginx/html`, the folder that nginx serves.

Start it:

```sh
podman kube play bridge.yaml
```

```text
Pod:
fdf46fc9082b4e5078aad64f1bb3aef4610f75d1549c9f4f64a030bbbc7443e1
Container:
c96293e4d12a4d695ad617868341aa9e576b2561d23ea262198b5147a0f71568

```

The output on this page was captured on a Podman 6.1.0 machine with other names and another port, then changed to match this page; your IDs differ.

Then check the result:

```sh
curl -s http://localhost:8080
podman exec bridge-web printenv MODE
```

```text
<h1>bridge v1</h1>
production
```

nginx serves the page from the ConfigMap, and the container sees `MODE=production` in its environment. The container is called `bridge-web`, because `podman kube play` puts the pod name in front of the container name.

## Where Podman keeps the ConfigMap

Podman has no ConfigMap object of its own. `podman kube play` reads the ConfigMap from the file and turns it into the things the pod asks for: an environment variable set on the container, and a volume that holds the files. A volume is storage that Podman manages outside the container. List the volumes to see it:

```sh
podman volume ls
```

```text
DRIVER      VOLUME NAME
local       bridge-config
```

The output is shortened to the lines of this page. Podman created a volume named after the ConfigMap and wrote `index.html` into it. When you play the file again with a changed ConfigMap, Podman writes the new content into that volume.

## A ConfigMap in its own file

Sometimes the settings belong in a separate file, for example one file of settings for each machine, while the pod file stays the same. The pod below reads all keys of the ConfigMap `probe-settings` at once with `envFrom`, and its container prints its environment with `env` and stops. `restartPolicy: Never` tells Podman not to start the container again when it exits.

Save this as `probe.yaml`:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: probe
spec:
  restartPolicy: Never
  containers:
  - name: env
    image: docker.io/library/busybox:1.37.0
    command:
    - env
    envFrom:
    - configMapRef:
        name: probe-settings
```

Then save the settings as `probe-settings.yaml`:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: probe-settings
data:
  TARGET: cargo
  INTERVAL: "30"
```

The quotes around `"30"` matter. A ConfigMap holds only text, and without quotes YAML reads `30` as a number.

Play the pod file alone first, to see what happens when the ConfigMap is missing:

```sh
podman kube play probe.yaml
```

```text
Error: configmap probe-settings not found
```

`podman kube play` reads only the files you give it, so it cannot find `probe-settings`. The failed run still left a pod `probe` behind in the state `Created`, so remove it before you try again. Then give the ConfigMap file with `--configmap`:

```sh
podman kube down probe.yaml
podman kube play --configmap probe-settings.yaml probe.yaml
```

```text
Pods stopped:
07765a5d54d85174270efb7f9045a86129a404ef277c292ab19fac16772b070a
Pods removed:
07765a5d54d85174270efb7f9045a86129a404ef277c292ab19fac16772b070a
Secrets removed:
Volumes removed:
Pod:
03fdc4ae781bddfcbd48c1f6a0e45f0527f53d3dc819667f47df694ce4c775f8
Container:
adbd4b8c68fad0a4915ca510e951670ceddd68ec3cc7eaee25cb9d34feb18826

```

Then check the result and clean up:

```sh
podman logs probe-env | grep -E 'TARGET|INTERVAL'
podman kube down probe.yaml
```

```text
TARGET=cargo
INTERVAL=30
Pods stopped:
03fdc4ae781bddfcbd48c1f6a0e45f0527f53d3dc819667f47df694ce4c775f8
Pods removed:
03fdc4ae781bddfcbd48c1f6a0e45f0527f53d3dc819667f47df694ce4c775f8
Secrets removed:
Volumes removed:
```

Every key of the ConfigMap became an environment variable with the same name. The flag `--configmap` can be given more than once, or with a comma-separated list of files. It works only with a local Podman: the remote client that talks to a Podman machine over a connection does not support it. Run the command inside the machine instead.

You now know how to give a pod its settings from a ConfigMap, as variables or as files, from the same file or from a separate one. The pod `bridge` still runs; it has settings, but no password and no place for data that must last.

## Common pitfalls

> [!WARNING]
> - A ConfigMap holds text only. Quote numbers and words such as `"30"` or `"true"`, or YAML reads them as another type.
> - `Error: configmap probe-settings not found` means the ConfigMap is neither in the played file nor in a `--configmap` file.
> - A failed `podman kube play` can leave a pod in the state `Created`. Run `podman kube down` with the same file before you play it again.
> - A ConfigMap volume without `items` writes every key as a file, so `MODE` would also appear in the web folder.
