import json
import ssl
import urllib.request
import urllib.error
import re
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

SA = Path("/var/run/secrets/kubernetes.io/serviceaccount")
API = "https://kubernetes.default.svc"
TLS = ssl.create_default_context(cafile=str(SA / "ca.crt"))

def api(method, path, body=None):
    req = urllib.request.Request(
        API + path,
        data=json.dumps(body).encode() if body else None,
        method=method,
        headers={
            "Authorization": "Bearer " + (SA / "token").read_text().strip(),
            "Content-Type": "application/json"
        }
    )
    with urllib.request.urlopen(req, context=TLS, timeout=5) as response:
        return json.load(response)

class Handler(BaseHTTPRequestHandler):
    def reply(self, code, message):
        self.send_response(code)
        self.end_headers()
        self.wfile.write(message.encode())

    def do_GET(self):
        self.reply(200, "healthy")

    def do_POST(self):
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 262144:
                return self.reply(400, "invalid size")

            alert = json.loads(self.rfile.read(size))

            if alert.get("rule") != "Shell spawned in shop pod":
                return self.reply(200, "ignored")

            fields = alert.get("output_fields", {})
            namespace = fields.get("k8s.ns.name")
            pod = fields.get("k8s.pod.name", "")
            cid = fields.get("container.id", "")

            if namespace != "shop":
                return self.reply(200, "ignored namespace")

            if not re.fullmatch(r"[a-z0-9][a-z0-9.-]{0,252}", pod):
                return self.reply(400, "invalid pod")

            if not re.fullmatch(r"[a-f0-9]{12,64}", cid):
                return self.reply(200, "missing container identity")

            path = "/api/v1/namespaces/shop/pods/" + pod

            current = api("GET", path)
            uid = current["metadata"]["uid"]

            containers = current.get("status", {}).get(
                "containerStatuses", []
            )

            if not any(
                c.get("containerID", "").split("://")[-1].startswith(cid)
                for c in containers
            ):
                return self.reply(200, "stale container identity")

            if current["metadata"].get("deletionTimestamp"):
                return self.reply(200, "already terminating")

            api("DELETE", path, {
                "apiVersion": "v1",
                "kind": "DeleteOptions",
                "preconditions": {"uid": uid}
            })

            print(json.dumps({
                "action": "DELETE_ACCEPTED",
                "namespace": namespace,
                "pod": pod,
                "uid": uid,
                "rule": alert["rule"],
                "container_id": cid
            }), flush=True)

            self.reply(200, "response accepted")

        except urllib.error.HTTPError as e:
            if e.code in (404, 409):
                return self.reply(200, "already replaced")
            print("API_ERROR", e.code, flush=True)
            self.reply(502, "API error")

        except Exception as e:
            print("RESPONSE_ERROR", str(e), flush=True)
            self.reply(400, "processing error")

print("Falco response listener ready on port 8080", flush=True)
HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
