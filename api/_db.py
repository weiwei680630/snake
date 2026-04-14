import os, json, hmac, hashlib, base64
import firebase_admin
from firebase_admin import credentials, firestore

SECRET = os.environ.get("SESSION_SECRET", "snake-dev-secret-change-in-prod")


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
