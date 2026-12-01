# Run A Web Server As A User Service That Survives A Reboot

You start as `student` on a Fedora 45 machine with Podman. The image `docker.io/library/nginx:1.30.8-alpine` is in your store. The `beacon-147` web server must run as a systemd service of `student` and come back after every reboot, before anyone logs in.

1. The Quadlet file `~/.config/containers/systemd/beacon-147.container` runs the container `beacon-147` from that image and publishes port 8147 to port 80.
2. `beacon-147.service` starts with `default.target`, and the services of `student` run at boot without a login.
3. `beacon-147.service` is active now and answers on `http://localhost:8147/`.

Use `sudo` only to change linger. Do not use `podman generate systemd` or `podman run`, and do not reboot.
