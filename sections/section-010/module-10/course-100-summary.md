# Summary

Podman reads and writes Kubernetes YAML, the text format that Kubernetes uses to describe objects such as pods. `podman kube generate <pod> -f <file>` exports a pod from your container store to a file. The file holds `apiVersion: v1`, `kind: Pod`, the pod name and labels in `metadata`, and a `spec.containers` list with each container's name, image, command and ports. The infra container is not in the file. `-s` adds a Service object and `-t deployment` writes a Deployment.

`podman kube play <file>` creates the pods, containers and volumes that a file describes. It names each container `<pod>-<container>`, so the container `web` in the pod `bridge` becomes `bridge-web`. It refuses to create a pod whose name is in use; `--replace` removes the pods from the earlier run and creates them again. A PersistentVolumeClaim in the file becomes a Podman named volume.

`podman kube down <file>` stops and removes every pod the file describes. Named volumes stay unless you add `--force`. With `play` and `down`, the YAML file becomes the one place where the pod is defined, and you can keep it in Git and run it on another machine.

Key facts to remember:

- Publish ports on the pod, not on a container inside it.
- `podman kube play` creates; `--replace` recreates.
- `podman kube down` keeps named volumes.

<!-- astrona:playground:destroy -->
