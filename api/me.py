from http.server import BaseHTTPRequestHandler
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _db import get_db, get_session_user


class handler(BaseHTTPRequestHandler):

    def do_GET(self):
        username = get_session_user(self.headers)
        if not username:
            return self._json({"error": "Not authenticated"}, 401)

        db = get_db()
        doc = db.collection("users").document(username).get()
        if not doc.exists:
            return self._json({"error": "User not found"}, 404)

        user = doc.to_dict()
        self._json({"username": username, "high_score": user.get("high_score", 0)})

    def _json(self, data, status=200):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass
