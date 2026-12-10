# Add A Secret And Roll Out A ConfigMap Change With kube play

You start as `student` on a Fedora 45 machine with Podman. The pod `bridge-147` runs from `~/kube-147/bridge-147.yaml`: the container `web` serves the page from the ConfigMap `bridge-147-config` on port 8147, and keeps its data in the PersistentVolumeClaim `bridge-147-data` at `/data`. The team needs a database password in the pod and a new start page, without losing the data.

1. `~/kube-147/bridge-147.yaml` defines a Secret `bridge-147-secret` with the key `password` and the value `cargo-147-pass`, and the running container `bridge-147-web` gets that value as the environment variable `DB_PASSWORD`.
2. The ConfigMap `bridge-147-config` in the file holds the page `<h1>bridge-147 v2</h1>`, and `http://localhost:8147/` serves it.
3. The running pod `bridge-147` is a new pod created from the file, and the volume `bridge-147-data` still holds the file `token.txt` it had at the start.

Work as `student`, not as root. Do not remove the volume `bridge-147-data`, and do not change the image, the port or the names in the file.
