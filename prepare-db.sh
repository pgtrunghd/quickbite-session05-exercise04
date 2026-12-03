#!/usr/bin/env bash
set -euo pipefail
docker network inspect quickbite-net >/dev/null 2>&1 || docker network create quickbite-net
docker start quickbite-db >/dev/null
if ! docker network inspect quickbite-net --format '{{range .Containers}}{{println .Name}}{{end}}' | grep -qx quickbite-db; then
  docker network connect quickbite-net quickbite-db
fi
for attempt in {1..30}; do
  if docker exec quickbite-db pg_isready -U postgres >/dev/null; then break; fi
  sleep 1
done
for service in user restaurant order notification; do
  database="quickbite_${service}_db"
  if ! docker exec quickbite-db psql -U postgres -Atc "SELECT datname FROM pg_database" | grep -qx "$database"; then
    docker exec quickbite-db createdb -U postgres "$database"
  fi
done
