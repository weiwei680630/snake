from http.server import BaseHTTPRequestHandler
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _db import get_db, hash_password, make_token


class handler(BaseHTTPRequestHandler):

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length))
            username = data.get("username", "").strip()
            password = data.get("password", "")
        except Exception as e:
            return self._json({"error": "Invalid JSON", "detail": str(e)}, 400)

        try:
            return self._do_register(username, password)
        except Exception as e:
            import traceback
            return self._json({"error": "Internal error", "detail": str(e), "trace": traceback.format_exc()}, 500)

    def _do_register(self, username, password):

        if not username or not password:
            return self._json({"error": "Username and password required"}, 400)
        if len(username) < 2 or len(username) > 30:
            return self._json({"error": "Username must be 2-30 characters"}, 400)
        if len(password) < 6:
            return self._json({"error": "Password must be at least 6 characters"}, 400)

        db = get_db()
        ref = db.collection("users").document(username)
        if ref.get().exists:
            return self._json({"error": "Username already taken"}, 409)

        ref.set({"password_hash": hash_password(password), "high_score": 0})

        token = make_token(username)
        body = json.dumps({"username": username, "high_score": 0}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Set-Cookie", f"session={token}; HttpOnly; Path=/; SameSite=Lax")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, data, status=200):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass
