#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

VERSION=$(bash scripts/release-version.sh)
IMAGE="driftsentinel:${VERSION}"
NAME="driftsentinel-release-test-$$"

cleanup() {
    docker rm -f "$NAME" >/dev/null 2>&1 || true
}

trap cleanup EXIT

echo "Building image: $IMAGE"

docker build \
  --label "org.opencontainers.image.revision=$(git rev-parse HEAD)" \
  -t "$IMAGE" .

docker run -d \
  --name "$NAME" \
  -p 127.0.0.1::8000 \
  "$IMAGE"

PORT=$(docker port "$NAME" 8000/tcp \
  | head -1 | awk -F: '{print $NF}')

HEALTHY=0

for i in $(seq 1 30); do
    if curl --max-time 3 -fsS \
      "http://127.0.0.1:$PORT/api/health"; then
        HEALTHY=1
        break
    fi
    sleep 2
done

if [ "$HEALTHY" != "1" ]; then
    docker logs "$NAME"
    echo "Release health check failed"
    exit 1
fi

bash scripts/smoke-test.sh \
  "http://127.0.0.1:$PORT"

echo
echo "===== VERIFIED RELEASE ====="
echo "Image: $IMAGE"

docker image inspect "$IMAGE" \
  --format 'Image ID: {{.Id}}'

echo "RELEASE VALIDATION PASSED"
