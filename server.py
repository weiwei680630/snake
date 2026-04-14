import http.server
import socketserver
import sqlite3
import hashlib
import json
import secrets
import urllib.parse

PORT = 3000
DB_PATH = "users.db"

# In-memory session store: token -> username
sessions = {}

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                high_score INTEGER DEFAULT 0
            )
        """)
        conn.commit()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

class GameHandler(http.server.SimpleHTTPRequestHandler):

    def log_message(self, *_):
        pass

    def send_json(self, data, status=200):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def read_json_body(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length)
        return json.loads(raw)

    def get_session_user(self):
        cookie = self.headers.get("Cookie", "")
        for part in cookie.split(";"):
            part = part.strip()
            if part.startswith("session="):
                token = part[len("session="):]
                return sessions.get(token)
        return None

    # ── routing ───────────────────────────────────────────────────────────────

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path

        if path == "/api/register":
            self.handle_register()
        elif path == "/api/login":
            self.handle_login()
        elif path == "/api/logout":
            self.handle_logout()
        elif path == "/api/score":
            self.handle_save_score()
        else:
            self.send_json({"error": "Not found"}, 404)

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path

        if path == "/api/me":
            self.handle_me()
        else:
            super().do_GET()

    # ── handlers ──────────────────────────────────────────────────────────────

    def handle_register(self):
        try:
            data = self.read_json_body()
            username = data.get("username", "").strip()
            password = data.get("password", "")
        except Exception:
            return self.send_json({"error": "Invalid JSON"}, 400)

        if not username or not password:
            return self.send_json({"error": "Username and password required"}, 400)
        if len(username) < 2 or len(username) > 30:
            return self.send_json({"error": "Username must be 2-30 characters"}, 400)
        if len(password) < 6:
            return self.send_json({"error": "Password must be at least 6 characters"}, 400)

        try:
            with get_db() as conn:
                conn.execute(
                    "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                    (username, hash_password(password))
                )
                conn.commit()
        except sqlite3.IntegrityError:
            return self.send_json({"error": "Username already taken"}, 409)

        token = secrets.token_hex(32)
        sessions[token] = username
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Set-Cookie", f"session={token}; HttpOnly; Path=/")
        body = json.dumps({"username": username, "high_score": 0}).encode()
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def handle_login(self):
        try:
            data = self.read_json_body()
            username = data.get("username", "").strip()
            password = data.get("password", "")
        except Exception:
            return self.send_json({"error": "Invalid JSON"}, 400)

        with get_db() as conn:
            row = conn.execute(
                "SELECT username, password_hash, high_score FROM users WHERE username = ?",
                (username,)
            ).fetchone()

        if not row or row["password_hash"] != hash_password(password):
            return self.send_json({"error": "Invalid username or password"}, 401)

        token = secrets.token_hex(32)
        sessions[token] = username
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Set-Cookie", f"session={token}; HttpOnly; Path=/")
        body = json.dumps({"username": row["username"], "high_score": row["high_score"]}).encode()
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def handle_logout(self):
        cookie = self.headers.get("Cookie", "")
        for part in cookie.split(";"):
            part = part.strip()
            if part.startswith("session="):
                token = part[len("session="):]
                sessions.pop(token, None)
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Set-Cookie", "session=; HttpOnly; Path=/; Max-Age=0")
        body = b'{"ok": true}'
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def handle_me(self):
        username = self.get_session_user()
        if not username:
            return self.send_json({"error": "Not authenticated"}, 401)
        with get_db() as conn:
            row = conn.execute(
                "SELECT username, high_score FROM users WHERE username = ?",
                (username,)
            ).fetchone()
        if not row:
            return self.send_json({"error": "User not found"}, 404)
        self.send_json({"username": row["username"], "high_score": row["high_score"]})

    def handle_save_score(self):
        username = self.get_session_user()
        if not username:
            return self.send_json({"error": "Not authenticated"}, 401)
        try:
            data = self.read_json_body()
            score = int(data.get("score", 0))
        except Exception:
            return self.send_json({"error": "Invalid JSON"}, 400)

        with get_db() as conn:
            conn.execute(
                "UPDATE users SET high_score = MAX(high_score, ?) WHERE username = ?",
                (score, username)
            )
            conn.commit()
            row = conn.execute(
                "SELECT high_score FROM users WHERE username = ?", (username,)
            ).fetchone()

        self.send_json({"high_score": row["high_score"]})


init_db()
with socketserver.TCPServer(("", PORT), GameHandler) as httpd:
    print(f"Snake game running at http://localhost:{PORT}")
    httpd.serve_forever()
