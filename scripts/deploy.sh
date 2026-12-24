#!/usr/bin/env bash
# Build the committed site on the swarm manager and deploy it as the `system488`
# stack. Set DOCKER_CONTEXT to use a context other than swarm1.
set -euo pipefail
cd "$(dirname "$0")/.."

export DOCKER_CONTEXT="${DOCKER_CONTEXT:-swarm1}"

if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
  echo "Uncommitted changes: commit first, so the image tag matches the code." >&2
  exit 1
fi

scripts/repos.py deployable
scripts/repos.py import

IMAGE_TAG="$(git show -s --format=%cd --date=format:%Y%m%d)-$(git rev-parse --short HEAD)"
export IMAGE_TAG

echo "Deploying system488:$IMAGE_TAG to $DOCKER_CONTEXT"
# From the commit, not the folder, so untracked files stay out of the image, plus
# what was just imported from the repositories at the versions in repos.lock.yaml.
context="$(mktemp -d)"
trap 'rm -rf "$context"' EXIT
git archive HEAD | tar -x -C "$context"
mkdir -p public/items
cp -R src/generated "$context/src/generated"
cp -R public/items "$context/public/items"
docker build -f docker/Dockerfile -t "system488:$IMAGE_TAG" "$context"
docker stack deploy --detach=false --resolve-image never -c docker-stack.yml system488
