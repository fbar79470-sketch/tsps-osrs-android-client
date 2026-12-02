#!/usr/bin/env python3
import http.server
import socketserver

PORT = 80

class Handler(http.server.SimpleHTTPRequestHandler):
    def extensions_map(self):
        m = super().extensions_map()
        m[".ws"] = "application/octet-stream"
        return m

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Pragma", "no-cache")
        super().end_headers()

    def log_message(self, fmt, *args):
        print("[config-server]", self.address_string(), fmt % args)

with socketserver.ThreadingTCPServer(("0.0.0.0", PORT), Handler) as httpd:
    print(f"Serving jav_config.ws and slr.ws on 0.0.0.0:{PORT}")
    httpd.serve_forever()
