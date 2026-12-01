#!/usr/bin/env bash
# Reference solution: pulse-147 with a health check every 10s, 2 retries and
# a restart when it turns unhealthy.
set -euo pipefail
lab="ats-147-lab-010-03-01"
if [[ "$(cat /etc/astrona-lab 2>/dev/null)" != "$lab" ]]; then
  printf 'Refusing to run outside the lab VM of %s\n' "$lab" >&2
  exit 1
fi
source "$(dirname "$0")/../bootstrap/helpers.sh"
as_student podman run -d --name pulse-147 -p 8147:80 \
  --health-cmd 'wget -q -O /dev/null -T 2 http://127.0.0.1/ || exit 1' \
  --health-interval 10s \
  --health-retries 2 \
  --health-timeout 3s \
  --health-on-failure restart \
  docker.io/library/nginx:1.30.8-alpine
wait_as_student 30 podman healthcheck run pulse-147
