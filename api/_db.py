import os, json, hmac, hashlib, base64
from http.server import BaseHTTPRequestHandler
import firebase_admin
from firebase_admin import credentials, firestore

SECRET = os.environ.get("SESSION_SECRET", "snake-dev-secret-change-in-prod")

ALLOWED_ORIGINS = {
    "https://weiwei680630.github.io",
    "http://localhost:3000",
}


class CORSHandler(BaseHTTPRequestHandler):
    def _cors_origin(self):
        origin = self.headers.get("Origin", "")
        return origin if origin in ALLOWED_ORIGINS else ""

    def _add_cors_headers(self):
        origin = self._cors_origin()
        if origin:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Credentials", "true")
            self.send_header("Vary", "Origin")

    def do_OPTIONS(self):
        origin = self._cors_origin()
        self.send_response(204)
        if origin:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Credentials", "true")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Vary", "Origin")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _json(self, data, status=200):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self._add_cors_headers()
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass


def get_db():
    """Return Firestore client, initializing Firebase app if needed."""
    if not firebase_admin._apps:
        key_json = os.environ.get("FIREBASE_KEY")
        if key_json:
            cred = credentials.Certificate(json.loads(key_json))
        else:
            # fallback for local development
            cred = credentials.Certificate("firebase-key.json")
        firebase_admin.initialize_app(cred)
    return firestore.client()


def init_db():
    pass  # Firestore needs no schema setup


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def make_token(username):
    sig = hmac.new(SECRET.encode(), username.encode(), hashlib.sha256).hexdigest()
    payload = f"{username}:{sig}"
    return base64.b64encode(payload.encode()).decode()


def verify_token(token):
    try:
        payload = base64.b64decode(token.encode()).decode()
        username, sig = payload.rsplit(":", 1)
        expected = hmac.new(SECRET.encode(), username.encode(), hashlib.sha256).hexdigest()
        if hmac.compare_digest(sig, expected):
            return username
    except Exception:
        pass
    return None


def get_session_user(headers):
    cookie = headers.get("Cookie", "")
    for part in cookie.split(";"):
        part = part.strip()
        if part.startswith("session="):
            return verify_token(part[len("session="):])
    return None
