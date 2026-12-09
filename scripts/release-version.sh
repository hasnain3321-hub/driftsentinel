#!/usr/bin/env bash
set -euo pipefail

COMMIT=$(git rev-parse --short=12 HEAD)

printf 'git-%s\n' "$COMMIT"
