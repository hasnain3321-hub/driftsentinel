#!/usr/bin/env bash
set -euo pipefail

URL="${1:-http://127.0.0.1:8095}"

curl -fsS "$URL/api/health" | python3 -c '
import json,sys
d=json.load(sys.stdin)
assert d["status"]=="healthy"
assert d["database"]=="connected"
print("Health and database: PASS")
'

curl -fsS "$URL/api/dashboard" | python3 -c '
import json,sys
d=json.load(sys.stdin)
assert "timeline" in d
assert "incidents" in d
print("Dashboard API: PASS")
'

curl -fsS "$URL/" > /dev/null
echo "Frontend: PASS"
echo "ALL SMOKE TESTS PASSED"
