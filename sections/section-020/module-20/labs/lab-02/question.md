# Run A Kubernetes Pod As A User Service With A Kube Unit

You start as `student` on a Fedora 45 machine with Podman and linger on. The Kubernetes YAML file `~/.config/containers/systemd/beacon-147.yaml` describes the pod `beacon-147`, and its image is already in your store. The pod must run as a systemd service of `student`, start at boot and take part in automatic updates.

1. The Quadlet file `~/.config/containers/systemd/beacon-147.kube` runs `beacon-147.yaml`, publishes port 8147 to port 80 and sets the auto-update policy `registry`.
2. `beacon-147.service` starts with `default.target`.
3. `beacon-147.service` is active, runs the pod `beacon-147` with the container `beacon-147-web`, and answers on `http://localhost:8147/`.

Do not change `beacon-147.yaml`, do not use `podman kube play` by hand, and do not reboot.
