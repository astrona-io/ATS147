---
learning_objectives:
- Use a ConfigMap, a Secret and a PersistentVolumeClaim with podman kube play and roll out a change with --replace
---
# Playground Guide: ConfigMaps, Secrets And Volumes In kube play

You work in a shell on a Fedora 45 virtual machine, logged in as `student`. Podman is installed, and the images `docker.io/library/nginx:1.30.8-alpine` and `docker.io/library/busybox:1.37.0` are in your store. Keep this shell open while you work through the pages of the module.

## Build the file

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
stringData:
  password: cargo-pass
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

Start it:

```sh
podman kube play bridge.yaml
```

Then check the result:

```sh
curl -s http://localhost:8080
podman exec bridge-web printenv MODE
podman exec bridge-web cat /etc/bridge-secret/password
podman secret ls
podman volume ls
podman exec bridge-web sh -c 'echo log-line-1 > /data/log.txt'
```

## Change and replace

Change `bridge v1` to `bridge v2` in `bridge.yaml`, then replace the pod:

```sh
podman kube play --replace bridge.yaml
```

Then check the result and clean up:

```sh
curl -s http://localhost:8080
podman exec bridge-web cat /data/log.txt
podman kube down bridge.yaml
podman volume rm bridge-config bridge-data bridge-secret
```

## Common pitfalls

> [!WARNING]
> - `podman kube play` without `--replace` fails while the pod `bridge` exists.
> - `podman kube down` keeps the volumes, including the one with the Secret files.
