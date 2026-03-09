#!/usr/bin/env python3
"""
CodeReview Platform - Backend Server
=====================================
Lab madhe ek PC var chalvaycha.
Admin panel: backup, clear all, clear by class.
"""

import http.server
import json
import os
import base64
import shutil
import zipfile
import io
import urllib.parse
from datetime import datetime

# ════════════════════════════════════════════════════
#  CONFIG
# ════════════════════════════════════════════════════
PORT = 8080
BASE_DIR        = os.path.dirname(os.path.abspath(__file__))
DATA_DIR        = os.path.join(BASE_DIR, "data")
SUBMISSIONS_FILE= os.path.join(DATA_DIR, "submissions.json")
UPLOADS_DIR     = os.path.join(DATA_DIR, "uploads")
BACKUPS_DIR     = os.path.join(DATA_DIR, "backups")

# ── ADMIN ACCOUNTS ─────────────────────────────────
# Format: "username": ("password", "full_name_required")
# Admin login la: Full Name + Username + Password teeno correct pahije
ADMIN_ACCOUNTS = {
    # username : (password,  required_full_name)
    "cs"       : ("cslab",   "modern"),
}

# ── TEACHER ACCOUNTS ───────────────────────────────
# Format: "teacher_id": "password"
TEACHER_ACCOUNTS = {
    "teacher01": "modern01",
    "teacher02": "modern02",
    "teacher03": "modern03",
    "teacher04": "modern04",
    "teacher05": "modern05",
    "teacher06": "modern06",
    "teacher07": "modern07",
    "teacher08": "modern08",
    "teacher09": "modern09",
    "teacher10": "modern10",
}

# ════════════════════════════════════════════════════
#  INIT
# ════════════════════════════════════════════════════
os.makedirs(DATA_DIR,    exist_ok=True)
os.makedirs(UPLOADS_DIR, exist_ok=True)
os.makedirs(BACKUPS_DIR, exist_ok=True)

if not os.path.exists(SUBMISSIONS_FILE):
    with open(SUBMISSIONS_FILE, "w") as f:
        json.dump([], f)


# ════════════════════════════════════════════════════
#  HELPERS
# ════════════════════════════════════════════════════
def load_submissions():
    try:
        with open(SUBMISSIONS_FILE, "r") as f:
            return json.load(f)
    except:
        return []


def save_submissions(data):
    with open(SUBMISSIONS_FILE, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def save_file(sub_id, filename, content_b64):
    folder = os.path.join(UPLOADS_DIR, sub_id)
    os.makedirs(folder, exist_ok=True)
    filepath = os.path.join(folder, filename)
    with open(filepath, "wb") as f:
        f.write(base64.b64decode(content_b64))
    return f"data/uploads/{sub_id}/{filename}"


def make_backup_zip(label="backup"):
    """Create a zip of current data/, return bytes"""
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    zip_name = f"{label}_{ts}.zip"
    zip_path = os.path.join(BACKUPS_DIR, zip_name)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        # submissions json
        if os.path.exists(SUBMISSIONS_FILE):
            zf.write(SUBMISSIONS_FILE, "submissions.json")
        # uploads folder
        for root, dirs, files in os.walk(UPLOADS_DIR):
            for file in files:
                fp = os.path.join(root, file)
                arcname = os.path.relpath(fp, DATA_DIR)
                zf.write(fp, arcname)
    print(f"  💾 Backup created: {zip_path}")
    return zip_path, zip_name


def get_stats():
    subs = load_submissions()
    stats = {"total": len(subs), "byClass": {}}
    for s in subs:
        cls = s.get("class", "Unknown")
        if cls not in stats["byClass"]:
            stats["byClass"][cls] = {"total": 0, "pending": 0, "complete": 0, "incomplete": 0}
        stats["byClass"][cls]["total"] += 1
        v = s.get("verdict", "pending")
        if v == "pending":     stats["byClass"][cls]["pending"] += 1
        elif v == "Complete":  stats["byClass"][cls]["complete"] += 1
        elif v == "Incomplete":stats["byClass"][cls]["incomplete"] += 1
    return stats


# ════════════════════════════════════════════════════
#  HTTP HANDLER
# ════════════════════════════════════════════════════
class Handler(http.server.SimpleHTTPRequestHandler):

    def log_message(self, fmt, *args):
        print(f"  [{datetime.now().strftime('%H:%M:%S')}] {fmt % args}")

    def send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", len(body))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def send_cors(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_OPTIONS(self):
        self.send_cors()

    # ── GET ──────────────────────────────────────────
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path   = parsed.path
        qs     = urllib.parse.parse_qs(parsed.query)

        # ── submissions list (metadata only, no file content)
        if path == "/api/submissions":
            cls  = qs.get("class", [None])[0]
            subs = load_submissions()
            if cls:
                subs = [s for s in subs if s.get("class") == cls]
            light = [{k: v for k, v in s.items() if k not in ("codeContent","outputContent")} for s in subs]
            self.send_json(light)
            return

        # ── single submission (full, with file paths)
        if path.startswith("/api/submission/"):
            sub_id = path.split("/")[-1]
            subs   = load_submissions()
            sub    = next((s for s in subs if s["id"] == sub_id), None)
            self.send_json(sub if sub else {"error": "Not found"}, 200 if sub else 404)
            return

        # ── admin: stats
        if path == "/api/admin/stats":
            self.send_json(get_stats())
            return

        # ── admin: list backups
        if path == "/api/admin/backups":
            files = sorted(os.listdir(BACKUPS_DIR), reverse=True) if os.path.exists(BACKUPS_DIR) else []
            files = [f for f in files if f.endswith(".zip")]
            self.send_json({"backups": files})
            return

        # ── admin: download backup zip
        if path.startswith("/api/admin/download-backup/"):
            fname = os.path.basename(path.split("/api/admin/download-backup/")[-1])
            fpath = os.path.join(BACKUPS_DIR, fname)
            if not os.path.exists(fpath):
                self.send_json({"error": "File not found"}, 404)
                return
            with open(fpath, "rb") as f:
                data = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "application/zip")
            self.send_header("Content-Disposition", f'attachment; filename="{fname}"')
            self.send_header("Content-Length", len(data))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(data)
            return

        # Serve static files
        super().do_GET()

    # ── POST ─────────────────────────────────────────
    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path   = parsed.path
        length = int(self.headers.get("Content-Length", 0))
        raw    = self.rfile.read(length)

        try:
            body = json.loads(raw)
        except:
            self.send_json({"error": "Invalid JSON"}, 400)
            return

        # ── Student: submit assignment
        if path == "/api/submit":
            subs   = load_submissions()
            sub_id = body.get("id", datetime.now().strftime("%Y%m%d%H%M%S%f"))
            body["id"]          = sub_id
            body["submittedAt"] = datetime.now().isoformat()
            body["verdict"]     = "pending"
            body["remark"]      = ""
            body["signature"]   = ""
            body["reviewedBy"]  = ""

            # Save code file
            if body.get("codeFile"):
                cf  = body["codeFile"]
                ext = os.path.splitext(cf.get("name", "code.txt"))[1] or ".txt"
                b64 = base64.b64encode(cf["content"].encode("utf-8", errors="replace")).decode()
                cf["diskPath"] = save_file(sub_id, f"code{ext}", b64)
                cf.pop("content", None)

            # Save output file
            if body.get("outputFile"):
                of   = body["outputFile"]
                fname = of.get("name", "output.txt")
                if of.get("type") == "image":
                    b64 = of["content"].split(",", 1)[-1]
                else:
                    b64 = base64.b64encode(of["content"].encode("utf-8", errors="replace")).decode()
                of["diskPath"] = save_file(sub_id, fname, b64)
                of.pop("content", None)

            subs.append(body)
            save_submissions(subs)
            print(f"  ✅ Submit: {body.get('studentName')} | {body.get('class')} | {body.get('expNo')}")
            self.send_json({"ok": True, "id": sub_id})
            return

        # ── Teacher: review submission
        if path == "/api/review":
            sub_id = body.get("id")
            subs   = load_submissions()
            sub    = next((s for s in subs if s["id"] == sub_id), None)
            if not sub:
                self.send_json({"error": "Not found"}, 404)
                return
            sub["verdict"]    = body.get("verdict", "pending")
            sub["remark"]     = body.get("remark", "")
            sub["reviewedBy"] = body.get("reviewedBy", "")
            sub["reviewedAt"] = datetime.now().isoformat()
            if body.get("signature"):
                b64      = body["signature"].split(",", 1)[-1]
                sig_path = save_file(sub_id, "signature.png", b64)
                sub["signaturePath"] = sig_path
                sub["signature"]     = body["signature"]
            save_submissions(subs)
            print(f"  📝 Review: {sub.get('studentName')} → {sub['verdict']} by {sub['reviewedBy']}")
            self.send_json({"ok": True})
            return

        # ════════ ADMIN APIs ════════════════════════════

        # ── Admin: verify login (full_name + username + password teeno pahije)
        if path == "/api/admin/login":
            uid       = body.get("username", "").strip()
            pw        = body.get("password", "").strip()
            full_name = body.get("fullName", "").strip().lower()
            account   = ADMIN_ACCOUNTS.get(uid)
            if account and account[0] == pw and account[1].lower() == full_name:
                print(f"  🔐 Admin login: {uid}")
                self.send_json({"ok": True, "username": uid})
            else:
                self.send_json({"ok": False, "error": "Wrong credentials"}, 401)
            return

        # ── Admin: backup full data → returns zip download link
        if path == "/api/admin/backup":
            label = body.get("label", "backup")
            try:
                zip_path, zip_name = make_backup_zip(label)
                self.send_json({"ok": True, "filename": zip_name, "downloadUrl": f"/api/admin/download-backup/{zip_name}"})
            except Exception as e:
                self.send_json({"ok": False, "error": str(e)}, 500)
            return

        # ── Admin: clear ALL data
        if path == "/api/admin/clear-all":
            # Auto-backup first
            try:
                make_backup_zip("auto_before_clear_all")
            except:
                pass
            try:
                save_submissions([])
                if os.path.exists(UPLOADS_DIR):
                    shutil.rmtree(UPLOADS_DIR)
                os.makedirs(UPLOADS_DIR, exist_ok=True)
                print(f"  🗑️  ALL data cleared by admin")
                self.send_json({"ok": True})
            except Exception as e:
                self.send_json({"ok": False, "error": str(e)}, 500)
            return

        # ── Admin: clear data for one class
        if path == "/api/admin/clear-class":
            cls = body.get("class", "")
            if not cls:
                self.send_json({"ok": False, "error": "class required"}, 400)
                return
            # Auto-backup first
            try:
                make_backup_zip(f"auto_before_clear_{cls.replace('-','_')}")
            except:
                pass
            try:
                subs = load_submissions()
                # Find IDs to delete
                to_delete = [s["id"] for s in subs if s.get("class") == cls]
                # Remove from JSON
                subs = [s for s in subs if s.get("class") != cls]
                save_submissions(subs)
                # Remove upload folders
                for sid in to_delete:
                    folder = os.path.join(UPLOADS_DIR, sid)
                    if os.path.exists(folder):
                        shutil.rmtree(folder)
                print(f"  🗑️  Class {cls} cleared — {len(to_delete)} submissions removed")
                self.send_json({"ok": True, "deleted": len(to_delete)})
            except Exception as e:
                self.send_json({"ok": False, "error": str(e)}, 500)
            return

        self.send_json({"error": "Unknown endpoint"}, 404)


# ════════════════════════════════════════════════════
#  START
# ════════════════════════════════════════════════════
if __name__ == "__main__":
    os.chdir(BASE_DIR)
    server = http.server.HTTPServer(("0.0.0.0", PORT), Handler)

    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
    except:
        try:
            local_ip = socket.gethostbyname(socket.gethostname())
        except:
            local_ip = "?? — run: hostname -I"

    print()
    print("═" * 55)
    print("   🚀  CodeReview Server चालू झाला!")
    print("═" * 55)
    print(f"   📡  LAN IP   →  http://{local_ip}:{PORT}")
    print(f"   💻  Local    →  http://localhost:{PORT}")
    print(f"   📁  Data     →  {DATA_DIR}")
    print("═" * 55)
    print("   👨‍🏫  Teacher/Student वरील IP browser मध्ये टाकतात")
    print("   🔐  Admin    →  admin / Admin@123")
    print("   🔐  Admin    →  hod   / Hod@456")
    print("═" * 55)
    print("   ⚠️   हे Terminal बंद करू नका!")
    print("═" * 55)
    print()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n   🛑  Server बंद झाला.")
