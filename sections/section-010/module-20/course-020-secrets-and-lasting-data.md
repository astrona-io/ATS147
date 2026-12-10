# Secrets And Lasting Data

The web server `bridge` now gets its settings from a ConfigMap, but it still lacks two things. It needs the password of the `cargo` database, and that password should not sit in plain text in a ConfigMap. It also needs a folder for data that must survive when the pod is removed and created again. Kubernetes has an object for each: a Secret for the password and a PersistentVolumeClaim for the storage.

## Write the Secret

A Secret is a Kubernetes object that holds sensitive values, such as passwords or keys, as key and value pairs. Under `data`, every value is written in base64, a way to write any bytes as plain letters and digits. Base64 is an encoding, not encryption: anyone who reads the file can turn it back. Encode the password `cargo-pass`:

```sh
printf 'cargo-pass' | base64
```

```text
Y2FyZ28tcGFzcw==
```

`printf` prints the text without a newline at the end, so the newline does not become part of the password. A Secret can also hold plain text under the key `stringData` instead of `data`; `podman kube play` accepts both.

## Add the Secret and the PersistentVolumeClaim

A PersistentVolumeClaim is a Kubernetes object that asks for storage that lives longer than a pod. `podman kube play` turns it into a Podman named volume with the same name. The `accessModes` and `storage` fields are required by Kubernetes; Podman reads only the name.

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
kind: Secret
metadata:
  name: bridge-secret
data:
  password: Y2FyZ28tcGFzcw==
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: bridge-data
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
    - name: DB_PASSWORD
      valueFrom:
        secretKeyRef:
          name: bridge-secret
          key: password
    volumeMounts:
    - name: site
      mountPath: /usr/share/nginx/html
    - name: password
      mountPath: /etc/bridge-secret
      readOnly: true
    - name: data
      mountPath: /data
  volumes:
  - name: site
    configMap:
      name: bridge-config
      items:
      - key: index.html
        path: index.html
  - name: password
    secret:
      secretName: bridge-secret
  - name: data
    persistentVolumeClaim:
      claimName: bridge-data
```

The container uses the Secret twice, so you can compare the two ways. `secretKeyRef` sets the environment variable `DB_PASSWORD`. The volume `password` writes every key of the Secret as a file into `/etc/bridge-secret`, and `readOnly: true` stops the container from changing it. The volume `data` mounts the PersistentVolumeClaim `bridge-data` at `/data`.

Start it. The old pod `bridge` still runs, so take it down first:

```sh
podman kube down bridge.yaml
podman kube play bridge.yaml
```

```text
Pods stopped:
fdf46fc9082b4e5078aad64f1bb3aef4610f75d1549c9f4f64a030bbbc7443e1
Pods removed:
fdf46fc9082b4e5078aad64f1bb3aef4610f75d1549c9f4f64a030bbbc7443e1
Secrets removed:
Volumes removed:
Volumes:
bridge-data
Secrets:
840551d60201fc4417ba1f495
Pod:
3828620eec50f30eda211d5e01ec672014e34d98e6e528aae825c024a3f84775
Container:
7641f53592c08fc9faa45c854951e27f63e8c2af38d96f2b74e425cc4ad459e0

```

The output was captured on a Podman 6.1.0 machine with other names and another port, then changed to match this page. This time `podman kube play` reports a volume and a secret as well as the pod.

## What Podman made from the Secret

`podman kube play` saved the Secret as a Podman secret. A Podman secret is a value that Podman stores apart from images and containers and hands to a container when it starts. List the secrets and read the password inside the container both ways:

```sh
podman secret ls
podman exec bridge-web printenv DB_PASSWORD
podman exec bridge-web cat /etc/bridge-secret/password
```

```text
ID                         NAME           DRIVER      CREATED        UPDATED
840551d60201fc4417ba1f495  bridge-secret  file        2 seconds ago  2 seconds ago
cargo-pass
cargo-pass
```

The secret has the name of the Kubernetes Secret and the driver `file`. The driver decides where Podman keeps the value; `file` stores it in a file in your own container storage. Inside the container, Podman already decoded the base64, so both the variable and the file hold `cargo-pass`.

The two ways are not equally safe. An environment variable becomes part of the container's configuration, and `podman inspect` prints it in plain text:

```sh
podman inspect bridge-web --format '{{range .Config.Env}}{{println .}}{{end}}' | grep DB_
```

```text
DB_PASSWORD=cargo-pass
```

Anyone who can inspect the container can read the password, and some programs print their whole environment in error messages. The file in `/etc/bridge-secret` does not appear in `podman inspect`. Prefer the file when the application can read its password from a file.

## Data that lasts

The PersistentVolumeClaim became the named volume `bridge-data`. Podman also created a volume for the Secret files, named after the Secret, next to the one for the ConfigMap:

```sh
podman volume ls
```

```text
DRIVER      VOLUME NAME
local       bridge-config
local       bridge-data
local       bridge-secret
```

The output is shortened to the lines of this page. Write a file into the data volume, so you can check later that it survives:

```sh
podman exec bridge-web sh -c 'echo log-line-1 > /data/log.txt'
podman exec bridge-web cat /data/log.txt
```

```text
log-line-1
```

The file lives in the volume `bridge-data`, not in the container. You now have a pod with settings, a password and lasting data, all described in one file. What is still open is how to change a setting in that file and roll the change out without losing `log.txt`.

## Common pitfalls

> [!WARNING]
> - Base64 is not encryption. Treat `bridge.yaml` with a Secret in it like a password file, and keep it out of public Git repositories.
> - `echo 'cargo-pass' | base64` adds a newline to the password. Use `printf`.
> - A Secret used as an environment variable shows in plain text in `podman inspect`. Mount it as a file when the application allows it.
> - The volume for the Secret files stays after the pod is removed, so the password stays on disk until you remove that volume.
