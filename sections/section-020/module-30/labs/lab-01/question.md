# Fix A Quadlet Web Server That Does Not Start

You start as `student` on a Fedora 45 machine with Podman. The Quadlet files `~/.config/containers/systemd/beacon-147.container` and `~/.config/containers/systemd/starfleet-147.pod` should run the `beacon-147` web server from `docker.io/library/nginx:1.30.8-alpine` in the pod `starfleet-147`, published on port 8147. `systemctl --user start beacon-147.service` fails.

1. systemd has the units `beacon-147.service` and `starfleet-147-pod.service`, and `beacon-147.container` sets the container name `beacon-147` and joins `starfleet-147.pod`.
2. The container `beacon-147` runs in the pod `starfleet-147` and was started by `beacon-147.service`.
3. `beacon-147.service` and `starfleet-147-pod.service` are active, and `http://localhost:8147/` answers with the nginx page.

Keep the file names, the pod name, the image and port 8147. Do not use `podman run` or `podman pod create`, and do not reboot.
