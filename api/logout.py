import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _db import CORSHandler


class handler(CORSHandler):

    def do_POST(self):
        body = b'{"ok": true}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self._add_cors_headers()
        self.send_header("Set-Cookie", "session=; HttpOnly; Path=/; Max-Age=0; SameSite=None; Secure")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)
