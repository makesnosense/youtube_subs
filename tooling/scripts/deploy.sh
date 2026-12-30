#!/usr/bin/env bash
set -euo pipefail

repository_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
web_root=/home/projects/nginx-on-vps/www/yoursubs
compose=(docker compose --file "$repository_root/tooling/deployment/compose.yml")

if [[ ! -w "$web_root" ]]; then
  printf 'Cannot write to the Nginx web root at %s\n' "$web_root" >&2
  exit 1
fi

if [[ ! -s "$repository_root/backend/channels_list.txt" ]]; then
  printf 'Missing or empty backend/channels_list.txt\n' >&2
  exit 1
fi

exec 9< "$repository_root"
if ! flock -n 9; then
  printf 'A YourSubs deploy is already running from this checkout\n' >&2
  exit 1
fi

docker network inspect web >/dev/null
"${compose[@]}" config --quiet
build_dir=$(mktemp -d)
trap 'rm -rf -- "$build_dir"' EXIT
git -C "$repository_root" archive HEAD frontend | tar -x -C "$build_dir"

echo "Building the frontend"
docker run --rm --cpus=1 --memory=512m --memory-swap=1g \
  --user "$(id -u):$(id -g)" --env HOME=/tmp \
  --volume "$build_dir/frontend:/app" --workdir /app \
  node:24-bookworm-slim sh -ec 'npm ci --no-audit --no-fund && npm run build'

echo "Starting the backend and waiting for the feed"
"${compose[@]}" up --build --wait --wait-timeout 150

echo "Publishing the frontend"
dist="$build_dir/frontend/dist"
test -s "$dist/index.html"
rsync -a --exclude='/index.html' "$dist/" "$web_root/"
rsync -a "$dist/index.html" "$web_root/"

echo "Deployed https://yousub.k.vu"
