import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _db import get_db, hash_password, make_token, CORSHandler


class handler(CORSHandler):

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length))
            username = data.get("username", "").strip()
            password = data.get("password", "")
        except Exception:
            return self._json({"error": "Invalid JSON"}, 400)

        db = get_db()
        doc = db.collection("users").document(username).get()
        if not doc.exists:
            return self._json({"error": "Invalid username or password"}, 401)

        user = doc.to_dict()
        if user["password_hash"] != hash_password(password):
            return self._json({"error": "Invalid username or password"}, 401)

        token = make_token(username)
        body = json.dumps({"username": username, "high_score": user.get("high_score", 0)}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self._add_cors_headers()
        self.send_header("Set-Cookie", f"session={token}; HttpOnly; Path=/; SameSite=None; Secure")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)
