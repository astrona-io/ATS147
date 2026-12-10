#!/usr/bin/env bash
# Reference solution: a .network, a .volume and a .build file, and a .container
# file that names all three, then a daemon-reload and a start of bridge-147.service.
set -euo pipefail
lab="ats-147-lab-020-02-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/../bootstrap/helpers.sh"
write_student_file .config/containers/systemd/starfleet-147.network <<'UNIT'
[Network]
NetworkName=starfleet-147
Subnet=10.147.0.0/24
UNIT
write_student_file .config/containers/systemd/cargo-147.volume <<'UNIT'
[Volume]
VolumeName=cargo-147
UNIT
write_student_file .config/containers/systemd/bridge-147.build <<'UNIT'
[Build]
ImageTag=localhost/bridge-147:1.0
File=/home/student/bridge-147-site/Containerfile
SetWorkingDirectory=file
UNIT
write_student_file .config/containers/systemd/bridge-147.container <<'UNIT'
[Container]
ContainerName=bridge-147
Image=bridge-147.build
Network=starfleet-147.network
Volume=cargo-147.volume:/data
PublishPort=8147:80
UNIT
as_student systemctl --user daemon-reload
as_student systemctl --user start bridge-147.service
wait_as_student 60 curl -fsS http://localhost:8147/
