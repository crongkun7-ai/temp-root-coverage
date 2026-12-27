#!/usr/bin/env python3
"""TempRoot 自动上报接收服务（Python 标准库，无第三方依赖）。

软件 POST /report -> 校验白名单字段 -> 用服务器环境变量 GITHUB_TOKEN
在覆盖仓库创建 device-report Issue -> GitHub Actions 自动汇总。
令牌只存在服务器环境文件，绝不进 APK 或仓库。
"""
import json
import os
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

REPO = os.environ.get("GITHUB_REPO", "crongkun7-ai/temp-root-coverage")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
PORT = int(os.environ.get("PORT", "8787"))
MAX_BYTES = 16 * 1024
ALLOWED_STATUS = {"exact", "family-beta", "patched", "no-match"}


def clean(value, limit=200):
    return value[:limit] if isinstance(value, str) else ""


class Handler(BaseHTTPRequestHandler):
    def _json(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/health":
            self._json(200, {"ok": True, "service": "temp-root-coverage-report"})
        else:
            self._json(404, {"ok": False, "error": "not found"})

    def do_POST(self):
        if self.path != "/report":
            self._json(404, {"ok": False, "error": "not found"})
            return
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > MAX_BYTES:
            self._json(413, {"ok": False, "error": "invalid size"})
            return
        try:
            report = json.loads(self.rfile.read(length))
        except Exception:
            self._json(400, {"ok": False, "error": "invalid json"})
            return
        if report.get("schema") != "temproot-device-report-v1" or not isinstance(report.get("device"), dict):
            self._json(400, {"ok": False, "error": "invalid schema"})
            return
        d = report["device"]
        device = {
            "model": clean(d.get("model"), 80),
            "codename": clean(d.get("codename"), 80),
            "android": clean(d.get("android"), 40),
            "sdk": d.get("sdk") if isinstance(d.get("sdk"), int) else 0,
            "security_patch": clean(d.get("security_patch"), 20),
            "kernel": clean(d.get("kernel"), 160),
            "abi": clean(d.get("abi"), 40),
            "page_size": clean(d.get("page_size"), 20),
            "selinux": clean(d.get("selinux"), 40),
            "fingerprint": clean(d.get("fingerprint"), 240),
            "match_status": d.get("match_status") if d.get("match_status") in ALLOWED_STATUS else "no-match",
            "report_count": 1,
            "last_seen": clean(d.get("last_seen"), 30),
        }
        if not device["model"] or not device["kernel"] or not device["fingerprint"]:
            self._json(400, {"ok": False, "error": "missing model/kernel/fingerprint"})
            return
        if not TOKEN:
            self._json(500, {"ok": False, "error": "server not configured"})
            return
        safe = {
            "schema": "temproot-device-report-v1",
            "generated_at": clean(report.get("generated_at"), 30),
            "privacy": "no IMEI, serial number, phone number, or account identifier",
            "device": device,
            "boot_import": clean(report.get("boot_import"), 300),
            "profile_import": clean(report.get("profile_import"), 300),
        }
        issue = {
            "title": f"[机型上报] {device['model']} · {device['kernel']}",
            "body": "由 TempRoot 自动上报。\n\n```json\n" + json.dumps(safe, ensure_ascii=False, indent=2) + "\n```\n",
            "labels": ["device-report"],
        }
        req = urllib.request.Request(
            f"https://api.github.com/repos/{REPO}/issues",
            data=json.dumps(issue).encode(),
            headers={
                "Authorization": f"Bearer {TOKEN}",
                "Accept": "application/vnd.github+json",
                "Content-Type": "application/json",
                "User-Agent": "temp-root-coverage-server",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                created = json.loads(resp.read())
            self._json(201, {"ok": True, "issue": created.get("html_url"), "number": created.get("number")})
        except urllib.error.HTTPError as e:
            self._json(502, {"ok": False, "error": f"github {e.code}"})
        except Exception as e:
            self._json(502, {"ok": False, "error": type(e).__name__})

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args), flush=True)


if __name__ == "__main__":
    print(f"listening on 0.0.0.0:{PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
