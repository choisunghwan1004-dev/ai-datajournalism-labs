"""P2 V2.5 web launcher; existing V2.4 application stays unchanged."""
import base64
import binascii
import hmac
import os
import re
import sys
import webbrowser
import threading
from http.server import ThreadingHTTPServer
from app import DB, Handler


def create_server(port):
    public = os.environ.get('WEB_PUBLIC_HOST', '').strip().lower()
    user = os.environ.get('WEB_USER', 'p2')
    password = os.environ.get('WEB_PASSWORD', '')
    if public and not re.fullmatch(r'[a-z0-9][a-z0-9.-]*[a-z0-9]', public):
        raise ValueError('WEB_PUBLIC_HOST must be a hostname (no URL or port)')
    if (public or password) and (len(password) < 16 or not user or ':' in user):
        raise ValueError('Configure WEB_USER and WEB_PASSWORD (at least 16 characters)')
    expected = (user + ':' + password).encode('utf-8')

    class WebHandler(Handler):
        def end_headers(self):
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('X-Frame-Options', 'DENY')
            self.send_header('Referrer-Policy', 'same-origin')
            super().end_headers()

        def allowed(self, write=False):
            p = self.server.server_port
            local = {'localhost', '127.0.0.1', f'localhost:{p}', f'127.0.0.1:{p}'}
            host = self.headers.get('Host', '').lower()
            if host not in local and (not public or host != public):
                self.send_data({'error': 'Invalid host'}, status=403)
                return False
            if password:
                try:
                    scheme, value = self.headers.get('Authorization', '').split(' ', 1)
                    valid = scheme.lower() == 'basic' and hmac.compare_digest(base64.b64decode(value, validate=True), expected)
                except (ValueError, binascii.Error):
                    valid = False
                if not valid:
                    self.send_response(401)
                    self.send_header('WWW-Authenticate', 'Basic realm="P2", charset="UTF-8"')
                    self.send_header('Content-Length', '0')
                    self.send_header('Cache-Control', 'no-store')
                    self.end_headers()
                    return False
            if write:
                origin = self.headers.get('Origin')
                allowed_origin = ('https://' if public and host == public else 'http://') + host
                if (origin and origin != allowed_origin) or self.headers.get('Sec-Fetch-Site') == 'cross-site':
                    self.send_data({'error': 'Cross-site request blocked'}, status=403)
                    return False
            return True

        def do_GET(self):
            if self.allowed():
                super().do_GET()

        def do_POST(self):
            if self.allowed(write=True):
                super().do_POST()

    if not DB.is_file():
        raise FileNotFoundError('Missing data/Korea_Japan_Integrated_V1.2.sqlite; extract full ZIP')
    return ThreadingHTTPServer(('127.0.0.1', port), WebHandler)


if __name__ == '__main__':
    port = int(os.environ.get('PORT', '8877'))
    with create_server(port) as server:
        url = f'http://127.0.0.1:{server.server_port}/'
        print('P2 WEB V2.5 |', url, flush=True)
        print('Loopback only. For public access use authenticated HTTPS reverse proxy.', flush=True)
        if '--open' in sys.argv:
            threading.Timer(0.5, lambda: webbrowser.open(url)).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
