import json
import subprocess
import time
from datetime import datetime, timezone

def kubectl(namespace, resource, name):
    result = subprocess.check_output([
        "kubectl", "--context=kubelaunch",
        "--request-timeout=5s",
        "-n", namespace, "get",
        resource, name, "-o", "json"
    ], text=True, timeout=8)
    return json.loads(result)

def save(data):
    subprocess.run([
        "docker", "exec", "-i",
        "driftsentinel-app", "python",
        "/app/backend/record.py"
    ], input=json.dumps(data), text=True,
       check=True, timeout=10)

while True:
    try:
        app = kubectl("argocd", "application", "driftsentinel")
        dep = kubectl("driftsentinel", "deployment", "driftsentinel")

        status = app.get("status", {})
        data = {
            "sync": status.get("sync", {}).get("status", "Unknown"),
            "health": status.get("health", {}).get("status", "Unknown"),
            "replicas": dep["spec"].get("replicas", 0),
            "ready": dep.get("status", {}).get("readyReplicas", 0),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        save(data)
        print(data, flush=True)

    except Exception as exc:
        print("Monitoring error:", exc, flush=True)

    time.sleep(2)
