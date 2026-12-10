# Kube Units

Many applications already exist as Kubernetes YAML: a file that describes a pod and its containers. `podman kube play` runs such a file on your machine, but a pod that you start by hand does not come back after a reboot. A `.kube` file makes systemd run `podman kube play` for you, so the whole pod becomes one user service.

## The YAML file

The YAML file is a normal Kubernetes pod definition. Save this as `~/.config/containers/systemd/beacon.yaml`:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: beacon
spec:
  containers:
  - name: web
    image: docker.io/library/nginx:1.30.8-alpine
    ports:
    - containerPort: 80
```

The pod is called `beacon` and has one container called `web`. `podman kube play` names each container `<pod>-<container>`, so this container becomes `beacon-web`. The YAML file publishes no port on the host; the `.kube` file does that.

## The kube file

The `[Kube]` section of a `.kube` file holds the settings of `podman kube play`. Save this as `~/.config/containers/systemd/beacon.kube`:

```ini
[Unit]
Description=beacon pod from Kubernetes YAML

[Kube]
Yaml=beacon.yaml
PublishPort=8080:80
AutoUpdate=registry

[Install]
WantedBy=default.target
```

`Yaml` is the path of the YAML file. A path without a leading `/` is relative to the folder of the `.kube` file, so `beacon.yaml` means the file next to it. `PublishPort` publishes container port 80 on host port 8080, the same as `--publish`; it works even when the YAML file has no `hostPort`, and it wins over a `hostPort` that the YAML file sets. `AutoUpdate=registry` marks the containers for `podman auto-update`, which pulls a newer image from the registry when the tag points to a new digest. The `[Install]` section starts the service at boot, as for a `.container` file.

The file becomes `beacon.service`. Reload systemd and look at the commands it runs:

```sh
systemctl --user daemon-reload
systemctl --user cat beacon.service | grep -E 'Type|ExecStart|ExecStopPost'
```

```text
Type=notify
ExecStart=/usr/bin/podman kube play --replace --service-container=true --annotation=io.containers.autoupdate=registry --publish 8080:80 /home/student/.config/containers/systemd/beacon.yaml
ExecStopPost=/usr/bin/podman kube down /home/student/.config/containers/systemd/beacon.yaml
```

The outputs on this page were captured on a Podman 6.1.0 machine with other names, another port and another user, then changed to match this page. The generator made the YAML path absolute and turned each key into a flag. `--replace` removes an old pod with the same name before it starts the new one. `--service-container=true` adds one more container, the service container, which systemd watches as the main process of the service. When the service stops, `podman kube down` removes the pod.

## Start the pod

Start it:

```sh
systemctl --user start beacon.service
```

Then check the result:

```sh
systemctl --user is-enabled beacon.service
podman pod ps --filter name=beacon
podman ps --pod --filter pod=beacon --format '{{.Names}} {{.PodName}}'
curl -s http://localhost:8080/ | grep title
```

```text
generated
POD ID        NAME        STATUS      CREATED             INFRA ID      # OF CONTAINERS
c33ed15638af  beacon      Running     About a minute ago  9133d3eeb7b1  2
c33ed15638af-infra beacon
beacon-web beacon
<title>Welcome to nginx!</title>
```

`generated` means the generator created the unit and linked it into `default.target.wants` because of the `[Install]` section; you do not run `systemctl --user enable`. The pod has two containers: the infra container, which holds the namespaces of the pod, and `beacon-web`. The service container is not in the pod, so `podman ps -a` lists it on its own, with a name that ends in `-service`.

![Diagram: beacon.kube names beacon.yaml with Yaml=; beacon.service runs podman kube play when it starts and podman kube down when it stops; kube play creates the pod beacon with an infra container and beacon-web, plus a service container that systemd watches](images/kube-unit.svg)

## Auto-update and the pod

Podman marks every container that a `.kube` service creates with the label `PODMAN_SYSTEMD_UNIT`, so `podman auto-update` knows which service to restart. The `AutoUpdate=registry` key added the annotation `io.containers.autoupdate=registry`. Ask `podman auto-update` what it would do, without changing anything:

```sh
podman auto-update --dry-run --format '{{.Unit}} {{.Container}} {{.Policy}} {{.Updated}}'
```

```text
beacon.service 7445d8ac5ce2 (beacon-web) registry false
```

The line shows that `beacon-web` belongs to `beacon.service` and uses the `registry` policy. `false` means no newer image is waiting, so nothing would change. When an update is found, `podman auto-update` pulls the image and restarts `beacon.service`, and `podman kube play --replace` creates the pod again.

A whole pod from Kubernetes YAML now runs as one user service, starts at boot and takes part in automatic updates. You can describe a full application with Quadlet files alone: networks, volumes, images, builds, containers and pods.

## Common pitfalls

> [!WARNING]
> - A relative `Yaml=` path is relative to the folder of the `.kube` file, not to your current folder.
> - Change the YAML file, then run `systemctl --user restart beacon.service`. The running pod does not read the file again by itself.
> - Do not start the same YAML file with `podman kube play` by hand as well. The service uses `--replace` and removes the pod you started.
> - `AutoUpdate=registry` needs a full image name with a registry, such as `docker.io/library/nginx:1.30.8-alpine`.
