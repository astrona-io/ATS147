# Helper functions for the setup and solution scripts of a Podman lab or
# playground. They run inside the Fedora VM as the VM administrator user
# (astrona), which has sudo. The learner works as LAB_USER with rootless
# Podman, so every learner-side command goes through as_student.
#
# Every lab and playground carries this file unchanged as bootstrap/helpers.sh
# (scripts/ci/check-course-structure.py compares it with
# scripts/ci/lab-files/vm-helpers.sh). Change the pins here, then copy the
# file into every lab and run scripts/ci/vm-lab.py.

LAB_USER=student

# Podman 6.1.3 is the version in the frozen Fedora 45 release repository
# ("fedora"). Installing only from that repository, never from "updates",
# pins Podman and every package it pulls in (conmon, crun, netavark,
# aardvark-dns, passt, containers-common, buildah, skopeo, podman-compose).
# The course image (ghcr.io/astrona-io/fedora-qcow2-image, podman layer)
# already has exactly these packages, the learner account with lingering
# enabled and every image below, so on it the install and preload steps
# find everything in place. The Podman install lab and its playground run
# on the plain Fedora Cloud 45 image and do the work.
PODMAN_PACKAGES=(podman-6.1.3-1.fc45 podman-compose passt buildah skopeo container-selinux)

# Every image a lab or playground uses, pinned by tag and digest. The digest
# is the multi-arch index digest on the upstream registry.
IMAGE_HELLO=quay.io/podman/hello:latest@sha256:41316c18917a27a359ee3191fd8f43559d30592f82a144bbc59d9d44790f6e7a
IMAGE_NGINX=docker.io/library/nginx:1.30.8-alpine@sha256:8eb04fe3b385090e9aa02961f77398ad09b6bf33ab07f6669a5bb7acce22c0d3
IMAGE_POSTGRES=docker.io/library/postgres:18.7-alpine@sha256:0115267ab5a509022df9319c77be365cef335adb71556c75f60f5360ee247e71
IMAGE_VALKEY=docker.io/valkey/valkey:9.2.1-alpine@sha256:3ad5a213cb1bc2fd4a113c89b6248a88655a6bf1dda69519d04e03cd3e3d2742
IMAGE_REGISTRY=docker.io/library/registry:3.1.2@sha256:82f6ff4a7f982960c8aa51617fea3aabc485df6e55cce80d22deb1de36f1bc3c
IMAGE_BUSYBOX=docker.io/library/busybox:1.37.0@sha256:a7dbc319b1438115a207e11930dc4bb3e643dcb3ec0bdd694bb36cd8fad289ec

# Create the learner account if the base image does not have it. useradd on
# Fedora gives the new user a subordinate UID/GID range in /etc/subuid and
# /etc/subgid, which rootless Podman needs. The pages use sudo, so the
# learner also gets passwordless sudo. Safe to run more than once.
ensure_lab_user() {
  if ! id -u "$LAB_USER" >/dev/null 2>&1; then
    sudo useradd -m -s /bin/bash "$LAB_USER"
  fi
  if ! sudo test -f "/etc/sudoers.d/90-$LAB_USER"; then
    echo "$LAB_USER ALL=(ALL) NOPASSWD:ALL" | sudo tee "/etc/sudoers.d/90-$LAB_USER" >/dev/null
    sudo chmod 0440 "/etc/sudoers.d/90-$LAB_USER"
  fi
}

student_uid() {
  ensure_lab_user
  id -u "$LAB_USER"
}

# Run a command as the learner, inside the learner's systemd user session.
as_student() {
  local uid
  uid="$(student_uid)"
  (cd / && sudo -n -u "$LAB_USER" env HOME="/home/$LAB_USER" \
    XDG_RUNTIME_DIR="/run/user/$uid" \
    DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/$uid/bus" "$@")
}

# Write stdin to a file in the learner's home directory, owned by the learner.
write_student_file() {
  local path="/home/$LAB_USER/$1"
  as_student mkdir -p "$(dirname "$path")"
  as_student tee "$path" >/dev/null
}

require_selinux_enforcing() {
  if [[ "$(getenforce)" != Enforcing ]]; then
    printf 'SELinux must be enforcing in the lab VM, found %s\n' "$(getenforce)" >&2
    return 1
  fi
}

# Turn off every package repository except the frozen Fedora 45 release
# repository ("fedora"), so a learner's `sudo dnf install podman` installs the
# same pinned versions as the bootstrap.
freeze_package_repositories() {
  local ids
  sudo cloud-init status --wait >/dev/null 2>&1 || true
  # Fedora 45 keeps its .repo files in /usr/share/dnf5/repos.d, not in
  # /etc/yum.repos.d, so disable the repositories with a dnf5 override file
  # instead of editing the .repo files.
  ids="$(sudo dnf -q repo list --enabled 2>/dev/null | awk 'NR > 1 && $1 != "fedora" { print $1 }' || true)"
  sudo mkdir -p /etc/dnf/repos.override.d
  if [[ -n "$ids" ]]; then
    printf '[%s]\nenabled=0\n\n' $ids | sudo tee /etc/dnf/repos.override.d/90-astrona-lab.repo >/dev/null
  fi
  if sudo dnf -q repo list --enabled 2>/dev/null | awk 'NR > 1 { print $1 }' | grep -qvx fedora; then
    printf 'Could not limit dnf to the fedora repository\n' >&2
    return 1
  fi
}

# Install packages from the frozen release repository, with retries.
# install_packages <package...>
install_packages() {
  local attempt
  if rpm -q "$@" >/dev/null 2>&1; then
    return 0
  fi
  for attempt in 1 2 3; do
    if sudo dnf -y -q --repo=fedora --setopt=install_weak_deps=False install "$@"; then
      return 0
    fi
    sleep 10
  done
  printf 'Could not install %s\n' "$*" >&2
  return 1
}

# Prepare the VM: SELinux enforcing, frozen repositories, the pinned Podman
# packages.
install_podman() {
  ensure_lab_user
  require_selinux_enforcing
  freeze_package_repositories
  install_packages "${PODMAN_PACKAGES[@]}"
  rpm -q "${PODMAN_PACKAGES[0]}" >/dev/null
}

# Keep the learner's systemd user session running without a login, and wait
# until its D-Bus socket answers.
enable_linger() {
  local uid attempt
  uid="$(student_uid)"
  sudo loginctl enable-linger "$LAB_USER"
  for attempt in $(seq 1 60); do
    if sudo test -S "/run/user/$uid/bus"; then
      return 0
    fi
    sleep 2
  done
  printf 'Timed out waiting for the systemd user session of %s\n' "$LAB_USER" >&2
  return 1
}

disable_linger() {
  sudo loginctl disable-linger "$LAB_USER"
}

# Succeed when a container store already holds the image under its tag, at
# the pinned digest (the course image ships every pinned image).
# has_image <store: student|root> <name:tag> <sha256:digest>
has_image() {
  local store="$1" tagged="$2" digest="$3" found
  if [[ "$store" == root ]]; then
    found="$(sudo podman image inspect --format '{{.Digest}} {{.RepoDigests}}' "$tagged" 2>/dev/null)" || return 1
  else
    found="$(as_student podman image inspect --format '{{.Digest}} {{.RepoDigests}}' "$tagged" 2>/dev/null)" || return 1
  fi
  [[ "$found" == *"$digest"* ]]
}

# Copy one pinned image into a container store under its tag, unless it is
# there already. Docker Hub images come from mirror.gcr.io first (same
# digests, no pull rate limit).
# copy_image <store: student|root> <name:tag@sha256:digest>
copy_image() {
  local store="$1" reference="$2" tagged name digest source attempt
  tagged="${reference%@*}"
  digest="${reference#*@}"
  name="${tagged%:*}"
  if has_image "$store" "$tagged" "$digest"; then
    return 0
  fi
  local sources=("$name@$digest")
  case "$name" in
    docker.io/*) sources=("mirror.gcr.io/${name#docker.io/}@$digest" "$name@$digest") ;;
  esac
  for attempt in 1 2 3 4; do
    for source in "${sources[@]}"; do
      if [[ "$store" == root ]]; then
        sudo skopeo copy -q "docker://$source" "containers-storage:$tagged" && return 0
      else
        as_student skopeo copy -q "docker://$source" "containers-storage:$tagged" && return 0
      fi
    done
    sleep $((attempt * 10))
  done
  printf 'Could not preload %s\n' "$reference" >&2
  return 1
}

# Preload images into the learner's rootless store, so `podman run` with the
# tag starts at once and the lab never depends on a registry rate limit.
preload_image() {
  local reference
  for reference in "$@"; do
    copy_image student "$reference"
  done
}

# Run the lab registry on localhost:5000 as a root container, so it is not in
# the learner's `podman ps`. Podman talks to it over plain HTTP.
start_lab_registry() {
  local attempt
  sudo mkdir -p /etc/containers/registries.conf.d
  printf '[[registry]]\nlocation = "localhost:5000"\ninsecure = true\n' |
    sudo tee /etc/containers/registries.conf.d/50-lab-registry.conf >/dev/null
  copy_image root "$IMAGE_REGISTRY"
  sudo podman run -d --replace --name lab-registry -p 5000:5000 "${IMAGE_REGISTRY%@*}" >/dev/null
  for attempt in $(seq 1 30); do
    if curl -fsS http://localhost:5000/v2/ >/dev/null 2>&1; then
      return 0
    fi
    sleep 2
  done
  printf 'The lab registry on localhost:5000 did not answer\n' >&2
  return 1
}

# Wait until a command, run as the learner, succeeds.
# wait_as_student <tries> <command...>
wait_as_student() {
  local tries="$1" attempt
  shift
  for attempt in $(seq 1 "$tries"); do
    if as_student "$@" >/dev/null 2>&1; then
      return 0
    fi
    sleep 2
  done
  printf 'Timed out: %s\n' "$*" >&2
  return 1
}
