#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
for service in user restaurant order notification; do
  (cd "$service-service" && ./gradlew bootJar && docker build --platform linux/amd64 -t "quickbite-$service-service:exercise04" .)
done
docker images --filter 'reference=quickbite-*-service:exercise04'
