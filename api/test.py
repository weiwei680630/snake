from http.server import BaseHTTPRequestHandler
import json, sys, os


class handler(BaseHTTPRequestHandler):

    def do_GET(self):
        info = {
            "python": sys.version,
            "cwd": os.getcwd(),
            "file": __file__,
            "path_0": sys.path[0] if sys.path else None,
        }
        try:
            import firebase_admin
            info["firebase_admin"] = "imported ok"
        except Exception as e:
            info["firebase_admin"] = f"FAILED: {e}"

        try:
            sys.path.insert(0, os.path.dirname(__file__))
            from _db import get_db
            info["_db"] = "imported ok"
        except Exception as e:
            info["_db"] = f"FAILED: {e}"

        body = json.dumps(info, indent=2).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass
