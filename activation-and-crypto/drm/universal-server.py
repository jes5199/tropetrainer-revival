#!/usr/bin/env python3
"""
Universal TropeTrainer 6 activation server — "the kinnor.com fantasy".

Answers EVERY request to the dead activation endpoint (www.kinnor.com/apps/activatewe6.cgi) with a
response that activates the client to the **highest license in every field**:
  - edition  = 8E (Deluxe + Tehillim), the top TTProduct tier
  - PRO       = on   (CD recording / student-use features)
  - iTunes    = 100  (the "unlimited" export sentinel)
  - readings  = unrestricted (no single-reading pin)

Because the activation code is a client-side MD5 over (prefix:serial:name"V6") and the server supplies
BOTH the code and the matching serial/name, it can mint a valid, self-consistent authorization for any
caller without knowing their real serial — so the same server reactivates anyone's v6 install.

Legitimacy: this is for reviving a defunct, orphaned product for its owners (Kinnor is gone and can
never issue codes again). Point `www.kinnor.com` at the host running this (hosts file / DNS), run it,
and do the in-app online activation with any 7-digit key code.

By default it activates everyone under a single synthetic identity. With --echo-name it instead names
each install after the computer it came from (from the request's `compname`), so different machines get
distinct, self-consistent registrations.

Usage:
    sudo python3 universal-server.py              # everyone -> max license, fixed identity
    sudo python3 universal-server.py --echo-name  # name each install after its computer name
    sudo python3 universal-server.py --version-check  # also answer the dead update check (stops the
                                                      # "Check for updates" popup from erroring)

Only v6 (build .422/.428 family) is supported/tested. v5 uses a different scheme (see docs).
"""
import argparse
import html
import http.server
import re
import urllib.parse
from ttkeygen import activation_code, split_name

# Highest edition tier. 8E = Deluxe + Tehillim. (80 Lite, 84 Standard, 86 Deluxe, 88 Tehillim, 8E both.)
MAX_PREFIX = "8E"
DEFAULT_NAME = "Kinnor Revival"
DEFAULT_SERIAL = "1234-5678-9abc"   # synthetic, valid-format; the code binds to whatever we send


def build_xactivate(serial: str, name: str) -> str:
    first, last = split_name(name)
    code = activation_code(serial, name, MAX_PREFIX)
    # field: code | first | last | serial | iTunes(100=unlimited) | PRO | SingleIDX | SingleHaftIDX
    return "X-Activate: " + "|".join([code, first, last, serial, "100", "PRO", "", ""])


def page_for(serial: str, name: str) -> bytes:
    xa = build_xactivate(serial, name)
    # The client reads the payload from the page <title> (HTMLViewer1_TitleChanged); HTML-escape so it
    # decodes back to the exact bytes we hashed.
    title = html.escape(xa, quote=True)
    body = html.escape(xa)
    return (f"<html><head><title>{title}</title></head>"
            f"<body>TropeTrainer universal activation<br>{body}</body></html>").encode("utf-8")


def make_handler(args):
    class H(http.server.BaseHTTPRequestHandler):
        def _send(self, body: bytes, ctype="text/html"):
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _handle(self):
            path = self.path
            # Answer the dead update check so the client's launch "Check for updates" doesn't error,
            # and optionally serve our own release-notes / news in place of Kinnor's.
            if args.version_check and "Version6.txt" in path:
                # Report the installed version so the client sees itself as up to date (no update prompt).
                self._send(args.report_version.encode() + b"\n", "text/plain")
                return
            if args.version_check and "RelNotes" in path:
                self._send(args.news.encode(), "text/plain")
                return
            name = args.name
            serial = args.serial
            if args.echo_name:
                q = urllib.parse.urlparse(path).query
                compname = urllib.parse.parse_qs(q).get("compname", [""])[0]
                compname = re.sub(r"[|<>]", "", compname).strip()
                if compname:
                    name = compname  # one token -> becomes first name; still self-consistent
            print(f"[activate] {self.command} {path[:80]}  ->  {MAX_PREFIX} PRO unlimited "
                  f"as {name!r}/{serial!r}")
            self._send(page_for(serial, name))

        def do_GET(self):
            self._handle()

        def do_POST(self):
            self._handle()

        def log_message(self, *a):
            pass

    return H


def main() -> None:
    ap = argparse.ArgumentParser(description="Universal max-license TropeTrainer 6 activation server.")
    ap.add_argument("--name", default=DEFAULT_NAME, help="registration name to mint (default: Kinnor Revival)")
    ap.add_argument("--serial", default=DEFAULT_SERIAL, help="serial to mint (synthetic ok; default 1234-5678-9abc)")
    ap.add_argument("--echo-name", action="store_true", help="name each install after its computer name")
    ap.add_argument("--version-check", action="store_true",
                    help="also answer the dead update check (Version6.txt + TT6RelNotes.txt) so it "
                         "doesn't error, and serve our own news")
    # Version6.txt is COMMA-split by the client (not dotted): it Val()'s field0 (major) and field2
    # (build), and field3 is the installer download URL. A dotted "6.0.428" makes a malformed array
    # and the window renders blank. Default to the installed build so the client sees itself as up to
    # date (no update prompt). To instead DISPLAY our news in the window, pass a *higher* build with a
    # non-installing URL, e.g. --report-version "6,0,999,http://127.0.0.1/none" and set --news; the
    # notes text shows on the newer-build branch, then the user declines the download.
    ap.add_argument("--report-version", default="6,0,428,",
                    help='comma form "major,minor,build,url" (default "6,0,428," = up to date, no prompt)')
    ap.add_argument("--news", default="TropeTrainer 6 - Community Revival. Kinnor is gone, but your "
                                      "software lives on. All editions unlocked; no server needed.",
                    help="release-notes/news text served to TT6RelNotes.txt (shown on the newer-build branch)")
    ap.add_argument("--port", type=int, default=80)
    ap.add_argument("--bind", default="0.0.0.0", help="interface (default all; the client hits 127.0.0.1)")
    args = ap.parse_args()
    print(f"Universal activation: every request -> edition {MAX_PREFIX} (Deluxe+Tehillim) + PRO + unlimited iTunes")
    print(f"Default sample code: {activation_code(args.serial, args.name, MAX_PREFIX)} "
          f"({args.name} / {args.serial})")
    print(f"Listening on {args.bind}:{args.port}. Point www.kinnor.com -> this host, then activate in-app.")
    http.server.HTTPServer((args.bind, args.port), make_handler(args)).serve_forever()


if __name__ == "__main__":
    main()
