# Roll Back A Broken Auto-Update Of A Quadlet Service

You start as `student` on a Fedora 45 machine with Podman. The registry on `localhost:5000` holds the working `beacon-147` web server as `localhost:5000/beacon-147:stable`, and the next release waits in `~/beacon-147/Containerfile`. The team wants the service to update itself, and to survive a bad release.

1. A Quadlet file makes `beacon-147.service` run the container `beacon-147` from `localhost:5000/beacon-147:stable`, publishing port 8147 to port 80. The service is marked for `podman auto-update` from the registry, and systemd reports it as started only once the container is healthy.
2. `beacon-147` checks `http://127.0.0.1/` from inside the container every 5 seconds and turns unhealthy after 2 failures in a row. Podman then kills the container, and systemd starts the service again on failure.
3. The release from `~/beacon-147/Containerfile` is built and in the registry as `localhost:5000/beacon-147:stable`.
4. `podman auto-update` has tried the new release on `beacon-147.service` and rolled it back: `beacon-147` runs the previous image again and is healthy.

Do not use `sudo`, do not change `~/beacon-147/Containerfile`, and leave the new release in the registry.
