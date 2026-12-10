# Restart A Web Server When Its Health Check Fails

You start as `student` on a Fedora 45 machine with Podman. The image `docker.io/library/nginx:1.30.8-alpine` is in your store. The `pulse-147` web server sometimes hangs, and nobody notices until a user complains.

1. The rootless container `pulse-147` runs the image above, publishes port 8147 to port 80, and checks `http://127.0.0.1/` from inside the container every 10 seconds. It turns unhealthy after 2 failures in a row.
2. Podman restarts `pulse-147` when it turns unhealthy.
3. `pulse-147` runs, and its health check passes now.

Do not use `sudo` or a systemd unit file.
