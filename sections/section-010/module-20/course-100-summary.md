# Summary

A Kubernetes YAML file can describe more than pods. A ConfigMap holds settings as key and value pairs. A pod reads them as environment variables with `configMapKeyRef` or `envFrom`, or as files through a `configMap` volume, where `items` picks the keys to write. Podman has no ConfigMap object: `podman kube play` sets the variables on the container and writes the files into a volume named after the ConfigMap. A ConfigMap can also live in its own file, given with `--configmap`; without it, `podman kube play` stops with `configmap <name> not found`.

A Secret holds sensitive values, written in base64 under `data` or as plain text under `stringData`. Base64 is an encoding, not encryption. `podman kube play` stores the Secret as a Podman secret with the same name and the driver `file`, and decodes the values for the container. A value used through `secretKeyRef` shows in plain text in `podman inspect`, while a value mounted through a `secret` volume appears only as a file inside the container, so the file is the safer way.

A PersistentVolumeClaim becomes a Podman named volume with the same name, and the data in it outlives every pod that uses it. To roll out a change, edit the file and run `podman kube play --replace`: Podman removes the old pod and its secret, keeps the volumes, and creates a new pod from the file. A plain `podman kube play` refuses to run while the pod exists. `podman kube down` removes the pods and secrets but keeps the volumes, including the one with the Secret files, unless you add `--force` or remove the volumes yourself.

Key facts to remember:

- ConfigMap: settings as variables or files; Secret: a Podman secret with driver `file`; PersistentVolumeClaim: a named volume.
- Quote numbers in a ConfigMap, and use `printf`, not `echo`, before `base64`.
- `--replace` and `podman kube down` keep named volumes.

<!-- astrona:playground:destroy -->
