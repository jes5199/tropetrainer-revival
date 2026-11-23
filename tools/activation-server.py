#!/usr/bin/env python3
"""
Local stand-in for Kinnor's dead activation server (www.kinnor.com/apps/activatewe6.cgi).

Run this, point the machine's `www.kinnor.com` at 127.0.0.1 (hosts file / --add-host in a container),
and run TropeTrainer 6's online activation with any 7-digit key code. This server replies with the
page the client expects; TropeTrainer's `HTMLViewer1_TitleChanged` handler reads the activation data
from the page <title> and activates the install.

The client accepts the activation data as the page TITLE, in the form:

    X-Activate: <code>|<first>|<last>|<serial>|<iTunesExportCount>|<PRO>|<SingleIDX>|<SingleHaftIDX>

- <code> is the activation code from tools/ttkeygen.py (computed from your serial+name+prefix).
- fields 1,2 join to the registration name; field 3 is the serial (SNV6).
- fields 4..7 are optional (leave empty, but keep the trailing pipes so all 8 fields exist).

Legitimacy: owner's own serial, defunct vendor, dead server, personal use; not for distribution.

Usage:
    sudo python3 activation-server.py --serial a101-34f6-2d52 --name "Jane Doe" [--prefix 84] [--port 80]
(Port 80 needs privilege; in the project's container it is run as root.)
"""
import argparse
import http.server
from ttkeygen import activation_code


def build_page(code: str, first: str, last: str, serial: str) -> str:
    # Optional fields (iTunes export count, PRO string, SingleIDX, SingleHaftIDX) left empty.
    xactivate = f"X-Activate: {code}|{first}|{last}|{serial}||||"
    # The handler reads the TITLE; body is cosmetic (shown in the activation window).
    return (
        f"<html><head><title>{xactivate}</title></head>"
        f"<body>TropeTrainer activation: {code}</body></html>"
    )


def make_handler(page: str):
    class H(http.server.BaseHTTPRequestHandler):
        def _serve(self):
            body = page.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            self._serve()

        def do_POST(self):
            self._serve()

        def log_message(self, fmt, *args):
            print("[req]", self.command, self.path)

    return H


def main() -> None:
    ap = argparse.ArgumentParser(description="Local TropeTrainer 6 activation server (owner reactivation).")
    ap.add_argument("--serial", required=True)
    ap.add_argument("--name", required=True, help="registration name, e.g. 'Jane Doe'")
    ap.add_argument("--prefix", default="84")
    ap.add_argument("--port", type=int, default=80)
    args = ap.parse_args()

    parts = args.name.split()
    first = parts[0] if parts else args.name
    last = " ".join(parts[1:]) if len(parts) > 1 else ""
    code = activation_code(args.serial, args.name, args.prefix)
    page = build_page(code, first, last, args.serial)

    print(f"Activation code: {code}")
    print(f"Serving X-Activate page on :{args.port}  (point www.kinnor.com -> 127.0.0.1)")
    print("Run TropeTrainer online activation with any 7-digit key code.")
    http.server.HTTPServer(("0.0.0.0", args.port), make_handler(page)).serve_forever()


if __name__ == "__main__":
    main()
