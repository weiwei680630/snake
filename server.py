import http.server
import socketserver

PORT = 3000

handler = http.server.SimpleHTTPRequestHandler

with socketserver.TCPServer(("", PORT), handler) as httpd:
    print(f"Snake game running at http://localhost:{PORT}")
    httpd.serve_forever()
