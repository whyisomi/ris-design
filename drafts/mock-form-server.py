#!/usr/bin/env python3
"""Локальный сервер для проверки формы РИС-Дизайн.

Запуск:
    python3 drafts/mock-form-server.py 8100

Страница: http://localhost:8100/drafts/form-preview.html
Заявки:   /tmp/opencode/leads.jsonl
"""
import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEADS = "/tmp/opencode/leads.jsonl"


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def _send_json(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Accept")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self._send_json(204, {})

    def do_POST(self):
        if urlparse(self.path).path != "/api/lead":
            self._send_json(404, {"success": "false", "message": "Not found"})
            return
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length).decode("utf-8", "replace")
        try:
            data = json.loads(raw)
            if not isinstance(data, dict):
                raise ValueError("not an object")
        except Exception:
            data = {k: v[0] for k, v in parse_qs(raw).items()}

        if data.get("botcheck"):
            self._send_json(400, {
                "success": "false",
                "message": "Заявка отклонена как спам (botcheck).",
            })
            return

        os.makedirs(os.path.dirname(LEADS), exist_ok=True)
        with open(LEADS, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(data, ensure_ascii=False) + "\n")

        self._send_json(200, {
            "success": "true",
            "message": "Заявка сохранена локально в %s" % LEADS,
        })
        print("LEAD:", json.dumps(data, ensure_ascii=False), flush=True)

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args), flush=True)


if __name__ == "__main__":
    import sys

    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8100
    print(f"Mock form server: http://localhost:{port}/drafts/form-preview.html")
    print(f"Leads file: {LEADS}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
