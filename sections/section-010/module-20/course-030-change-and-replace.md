# Change And Replace

Settings change. The team wants a new start page, and the only place that defines the page is the ConfigMap in `bridge.yaml`. Editing the file changes nothing by itself: the running pod still uses the values that `podman kube play` read when it created the pod. This part rolls out a change from the file and checks which objects Podman builds again and which ones it keeps.

## Edit the ConfigMap

Open `bridge.yaml` and change only the page in the ConfigMap at the top of the file, from `v1` to `v2`. The first object in the file then reads:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: bridge-config
data:
  MODE: production
  index.html: |
    <h1>bridge v2</h1>
```

Leave the Secret, the PersistentVolumeClaim and the pod as they are. Now play the file again, the way you started it:

```sh
podman kube play bridge.yaml
```

```text
Error: adding pod to state: name "bridge" is in use: pod already exists
```

The output on this page was captured on a Podman 6.1.0 machine with other names and another port, then changed to match this page. `podman kube play` creates objects; it does not update a pod that already exists. The pod `bridge` still runs and still serves `v1`.

## Replace the pod

The flag `--replace` tells `podman kube play` to remove the pods that the file describes before it creates them again. Run it:

```sh
podman kube play --replace bridge.yaml
```

```text
Pods stopped:
3828620eec50f30eda211d5e01ec672014e34d98e6e528aae825c024a3f84775
Pods removed:
3828620eec50f30eda211d5e01ec672014e34d98e6e528aae825c024a3f84775
Secrets removed:
a4f447782f8c062f99720bb62
Volumes removed:
Volumes:
bridge-data
Secrets:
da61b393ab8289e61eac44cb2
Pod:
8b75937c1004cf1411c39c8c44a624322a27adab591a04cb74eccff90259cb06
Container:
e7d2f26c0cb4b6fa3080b2faba54991306524a0a29edadd087bd5a42688f1e8b

```

The output has two halves. In the first half, Podman stops and removes the old pod and removes the Podman secret. The list `Volumes removed:` is empty, so no volume was touched. In the second half, Podman creates the secret again from the file, reuses the volume `bridge-data` and creates a new pod with a new ID.

Then check the result:

```sh
curl -s http://localhost:8080
podman exec bridge-web cat /data/log.txt
```

```text
<h1>bridge v2</h1>
log-line-1
```

The new pod serves the new page, because Podman wrote the changed ConfigMap into the volume `bridge-config` when it created the pod. The file `log.txt` is still there, because the volume `bridge-data` survived the replacement. The container is new, but the data is not.

![Diagram: podman kube play turns the ConfigMap, the Secret, the PersistentVolumeClaim and the Pod in bridge.yaml into Podman objects; podman kube down removes the pod and the secret and keeps the three volumes](images/kube-objects.svg)

The drawing shows what each object in `bridge.yaml` becomes in Podman, and which of those objects `podman kube down` removes.

## Take it down

`podman kube down` removes what the file created, but not all of it:

```sh
podman kube down bridge.yaml
podman volume ls
podman secret ls
```

```text
Pods stopped:
8b75937c1004cf1411c39c8c44a624322a27adab591a04cb74eccff90259cb06
Pods removed:
8b75937c1004cf1411c39c8c44a624322a27adab591a04cb74eccff90259cb06
Secrets removed:
da61b393ab8289e61eac44cb2
Volumes removed:
DRIVER      VOLUME NAME
local       bridge-config
local       bridge-data
local       bridge-secret
ID          NAME        DRIVER      CREATED     UPDATED
```

The output of `podman volume ls` is shortened to the lines of this page. The pod and the Podman secret are gone, and all three volumes stay. This protects your data: a later `podman kube play` of the same file finds `bridge-data` again with `log.txt` inside. It also means that the password file in `bridge-secret` stays on disk. The flag `--force` makes `podman kube down` remove the volumes as well. To remove them by name, which also works when the pod is already gone:

```sh
podman volume rm bridge-config bridge-data bridge-secret
```

```text
bridge-config
bridge-data
bridge-secret
```

You can now roll out a change from a Kubernetes YAML file: edit the file, run `podman kube play --replace` and check the result. The pod and its containers are new after every replacement, and the named volumes carry the data from one pod to the next.

## Common pitfalls

> [!WARNING]
> - Editing `bridge.yaml` changes nothing until you play it again. A running pod keeps the values it was created with.
> - `podman kube play` without `--replace` fails while the pod exists, and the pod keeps the old settings.
> - `--replace` keeps named volumes. If the data must really start empty, remove the volume yourself.
> - `podman kube down` without `--force` leaves the Secret volume, with the password file in it, on disk.
