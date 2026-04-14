from http.server import BaseHTTPRequestHandler
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _db import get_db, get_session_user


class handler(BaseHTTPRequestHandler):

    def do_POST(self):
        username = get_session_user(self.headers)
        if not username:
            return self._json({"error": "Not authenticated"}, 401)

        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length))
            score = int(data.get("score", 0))
        except Exception:
            return self._json({"error": "Invalid JSON"}, 400)

        db = get_db()
        ref = db.collection("users").document(username)
        doc = ref.get()
        current = doc.to_dict().get("high_score", 0) if doc.exists else 0
        high_score = max(current, score)
        ref.update({"high_score": high_score})

        self._json({"high_score": high_score})

    def _json(self, data, status=200):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass
