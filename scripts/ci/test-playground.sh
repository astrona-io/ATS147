#!/usr/bin/env bash
# Starts one playground and always destroys it.
#
#   scripts/ci/test-playground.sh sections/section-030/module-10/playground
#
# `astrona run` must finish: the playground VM boots, and its bootstrap
# (vm/install.sh, which runs bootstrap/setup.sh inside the VM) installs and
# checks Podman, the learner's systemd user session and the preloaded images.
# The bootstrap fails when one of them is missing, so a finished run is the
# test.
set -euo pipefail

dir=${1:?usage: test-playground.sh <playground directory>}
dir=$(cd "$dir" && pwd)
name=$(python3 -c 'import sys, yaml; print(yaml.safe_load(open(sys.argv[1]))["metadata"]["name"])' "$dir/config.yaml")

cleanup() {
  status=$?
  if [ "$status" -ne 0 ] && [ -n "${DIAGNOSTICS_DIR:-}" ]; then
    astrona diagnose "$name" -o "$DIAGNOSTICS_DIR/$name" --accept-terms --headless || true
  fi
  astrona destroy "$name" --accept-terms --headless </dev/null >/dev/null 2>&1 || true
  echo "destroyed $name"
  exit "$status"
}
trap cleanup EXIT

echo "::group::astrona run $name"
(cd "$dir" && astrona run -c . --headless --accept-terms --trust --yes)
echo "::endgroup::"
echo "PASS $name"
