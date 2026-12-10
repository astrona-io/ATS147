# Build And Run A Web Server With Quadlet Network, Volume And Build Units

You start as `student` on a Fedora 45 machine with Podman and linger on. The folder `~/bridge-147-site` holds a `Containerfile` and an `index.html` for the `bridge-147` status page, and the base image is already in your store. The page must run as a user service on its own network and volume, from an image that systemd builds.

1. `~/.config/containers/systemd/starfleet-147.network` creates the network `starfleet-147` with the subnet `10.147.0.0/24`, and `cargo-147.volume` in the same folder creates the volume `cargo-147`.
2. `bridge-147.build` in the same folder builds the image `localhost/bridge-147:1.0` from `/home/student/bridge-147-site/Containerfile`, with the folder of the Containerfile as the build context.
3. `bridge-147.container` runs the container `bridge-147` from `bridge-147.build`, on `starfleet-147.network`, with `cargo-147.volume` mounted at `/data`, and publishes port 8147 to port 80. `bridge-147.service` is active and serves the page on `http://localhost:8147/`.

Do not change the files in `~/bridge-147-site`, and do not use `podman build`, `podman run` or `podman network create` by hand.
