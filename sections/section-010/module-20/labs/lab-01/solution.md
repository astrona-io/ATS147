---
title: Terminal walkthrough
order: 10
summary: Add the Secret bridge-147-secret to bridge-147.yaml, change the ConfigMap page and roll out both changes with podman kube play --replace.
---
# Add A Secret And Roll Out A ConfigMap Change With kube play — Solution

You solve this lab by editing one file and playing it again twice. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check below turns green as you finish its task.

## Step 1: look at the starting state

Look at the file, the pod and the volume:

```sh
cat ~/kube-147/bridge-147.yaml
podman ps --pod --format '{{.Names}} {{.PodName}} {{.Status}}'
podman volume ls
podman secret ls
curl -s http://localhost:8147/
```

The file holds a ConfigMap, a PersistentVolumeClaim and the pod. The container is called `bridge-147-web`, and the page is `<h1>bridge-147 v1</h1>`. `podman secret ls` prints only its header line, because no secret exists yet. Every check fails at this point.

## Step 2: add the Secret and the variable (check `secret-env`)

Values under `data` in a Secret are base64. Encode the password, with `printf` so that no newline becomes part of it:

```sh
printf 'cargo-147-pass' | base64
```

```text
Y2FyZ28tMTQ3LXBhc3M=
```

Add a Secret object between the ConfigMap and the PersistentVolumeClaim, and an `env` entry with `secretKeyRef` to the container `web`. Save this as `~/kube-147/bridge-147.yaml`:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: bridge-147-config
data:
  index.html: |
    <h1>bridge-147 v1</h1>
---
apiVersion: v1
kind: Secret
metadata:
  name: bridge-147-secret
data:
  password: Y2FyZ28tMTQ3LXBhc3M=
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: bridge-147-data
spec:
  accessModes:
  - ReadWriteOnce
  resources:
    requests:
      storage: 1Gi
---
apiVersion: v1
kind: Pod
metadata:
  name: bridge-147
spec:
  containers:
  - name: web
    image: docker.io/library/nginx:1.30.8-alpine
    ports:
    - containerPort: 80
      hostPort: 8147
    env:
    - name: DB_PASSWORD
      valueFrom:
        secretKeyRef:
          name: bridge-147-secret
          key: password
    volumeMounts:
    - name: site
      mountPath: /usr/share/nginx/html
    - name: data
      mountPath: /data
  volumes:
  - name: site
    configMap:
      name: bridge-147-config
  - name: data
    persistentVolumeClaim:
      claimName: bridge-147-data
```

The pod still runs with the old settings, so replace it from the file:

```sh
podman kube play --replace ~/kube-147/bridge-147.yaml
```

Podman stops and removes the old pod, creates the Podman secret `bridge-147-secret` and a new pod, and reuses the volume `bridge-147-data`. Then check the result:

```sh
podman secret ls
podman exec bridge-147-web printenv DB_PASSWORD
```

The secret `bridge-147-secret` is listed with the driver `file`, and the second command prints `cargo-147-pass`. The check `secret-env` passes.

## Step 3: change the page (check `page-v2`)

Open `~/kube-147/bridge-147.yaml` and change the page in the ConfigMap from `v1` to `v2`. Leave everything else as it is. The ConfigMap at the top of the file then reads:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: bridge-147-config
data:
  index.html: |
    <h1>bridge-147 v2</h1>
```

Replace the pod again, so that Podman writes the changed ConfigMap into the pod:

```sh
podman kube play --replace ~/kube-147/bridge-147.yaml
```

Then check the result:

```sh
curl -s http://localhost:8147/
```

```text
<h1>bridge-147 v2</h1>
```

The check `page-v2` passes.

## Step 4: check the data (check `data-kept`)

The pod is new, but the volume `bridge-147-data` is the same one. Read the file that was in it at the start:

```sh
podman pod ps --format '{{.Name}} {{.Status}}'
podman exec bridge-147-web cat /data/token.txt
```

The pod `bridge-147` runs, and `token.txt` still holds the same token as before you began. Neither `--replace` nor the new Secret touched the named volume. The check `data-kept` passes.

## Step 5: submit

When `astrona submit --watch` shows every check passing, stop it and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab.

```sh
astrona submit --watch
```
