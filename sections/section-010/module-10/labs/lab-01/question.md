# Export A Pod To Kubernetes YAML And Recreate It

You start as `student` on a Fedora 45 machine with Podman. The pod `bridge-147` runs the container `web` from `docker.io/library/nginx:1.30.8-alpine` and publishes port 8147. The team wants the pod defined in a file instead of in commands.

1. `~/kube-147/bridge-147.yaml` is the Kubernetes YAML of the pod `bridge-147`, exported by Podman.
2. The original pod is gone, and a new pod `bridge-147` runs, created from that file.
3. The new pod answers on `http://localhost:8147/` with the nginx welcome page.

Work as `student`, not as root. Do not change the image or the port.
