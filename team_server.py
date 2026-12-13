#!/usr/bin/env python3
"""Local backend server for Srishti IT Education Team Member Cards."""

import csv
import json
import os
import socket
import threading
import webbrowser
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_DB = os.path.join(BASE_DIR, "members_records.json")
CSV_DB = os.path.join(BASE_DIR, "members_records.csv")
PORT = int(os.environ.get("PORT", "8080"))
DB_LOCK = threading.Lock()
CSV_HEADERS = [
    "Sr No",
    "Member ID",
    "Student Name",
    "Gender",
    "Career Dream",
    "Skill Focus",
    "Batch",
    "Joined Date",
    "Saved Timestamp",
]


def load_members():
    """Load saved members from JSON database."""
    if not os.path.exists(JSON_DB):
        return []
    try:
        with open(JSON_DB, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []


def write_databases(members):
    """Persist members list to both JSON and Excel-friendly UTF-8 BOM CSV."""
    with open(JSON_DB, "w", encoding="utf-8") as jf:
        json.dump(members, jf, ensure_ascii=False, indent=2)
    with open(CSV_DB, "w", encoding="utf-8-sig", newline="") as cf:
        writer = csv.writer(cf)
        writer.writerow(CSV_HEADERS)
        for idx, m in enumerate(members, start=1):
            writer.writerow([
                idx,
                m.get("id", ""),
                m.get("name", ""),
                m.get("gender", ""),
                m.get("role", ""),
                m.get("goal", ""),
                m.get("batch", ""),
                m.get("joined", ""),
                m.get("saved_at", m.get("created_at", "")),
            ])


def upsert_member(entry):
    """Add or update a member record safely."""
    with DB_LOCK:
        members = load_members()
        entry["saved_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        key = (entry.get("id") or "").strip()
        updated = False
        if key:
            for i, m in enumerate(members):
                if m.get("id") == key:
                    members[i] = entry
                    updated = True
                    break
        if not updated:
            members.insert(0, entry)
        write_databases(members)
        return len(members)


def get_lan_ip():
    """Return local Wi-Fi/LAN IP address for phone connections."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.connect(("8.8.8.8", 80))
        ip = sock.getsockname()[0]
        sock.close()
        return ip
    except Exception:
        return "127.0.0.1"


ADMIN_HTML = r"""<!DOCTYPE html>
<html lang="hi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Srishti IT Education Team · Member Tracker (Manu Goswami)</title>
<style>
  *{box-sizing:border-box;margin:0;padding:0}
  body{font-family:"Segoe UI","Nirmala UI",sans-serif;background:#05091a;color:#fff;padding:24px 16px 48px}
  .wrap{max-width:1060px;margin:0 auto}
  .top{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:14px;margin-bottom:22px;padding-bottom:16px;border-bottom:1px solid rgba(56,217,255,.2)}
  h1{font-size:1.45rem;color:#fde69e}
  .sub{font-size:.88rem;color:#8ee4ff;margin-top:3px}
  .btns{display:flex;flex-wrap:wrap;gap:10px}
  .btn{padding:10px 16px;border-radius:10px;border:none;font-weight:700;cursor:pointer;text-decoration:none;font-size:.9rem;display:inline-flex;align-items:center;gap:6px}
  .b-gold{background:linear-gradient(135deg,#fde69e,#d8a944);color:#171000}
  .b-cyan{background:rgba(56,217,255,.15);border:1px solid #38d9ff;color:#8ee4ff}
  .stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-bottom:20px}
  .stat{background:rgba(255,255,255,.05);border:1px solid rgba(56,217,255,.2);border-radius:14px;padding:16px}
  .stat span{font-size:.78rem;color:#9eb2e8;display:block}
  .stat b{font-size:1.8rem;color:#fde69e;display:block;margin-top:4px}
  .bar{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:14px;align-items:center}
  input{flex:1;min-width:220px;padding:11px 14px;border-radius:10px;border:1px solid rgba(255,255,255,.18);background:#0a1233;color:#fff;font-size:.95rem}
  .card{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.12);border-radius:16px;overflow:auto}
  table{width:100%;border-collapse:collapse;min-width:680px}
  th,td{padding:12px 14px;text-align:left;border-bottom:1px solid rgba(255,255,255,.08);font-size:.9rem}
  th{background:rgba(56,217,255,.08);color:#8ee4ff;font-size:.78rem;letter-spacing:.08em;text-transform:uppercase}
  tr:hover td{background:rgba(255,255,255,.03)}
  .pill{padding:3px 9px;border-radius:12px;font-size:.78rem;font-weight:700}
  .pm{background:rgba(56,217,255,.16);color:#8ee4ff}
  .pf{background:rgba(244,114,182,.18);color:#f9a8d4}
  .empty{text-align:center;padding:36px;color:#9eb2e8}
  .note{margin-top:14px;font-size:.82rem;color:#9eb2e8}
</style>
</head>
<body>
<div class="wrap">
  <div class="top">
    <div>
      <h1>📊 Srishti IT Education Team — Member Tracker</h1>
      <div class="sub">Mentor: Manu Goswami · फ़ोन लिंक: <b id="lanUrl">—</b></div>
    </div>
    <div class="btns">
      <a class="btn b-cyan" href="/">🪪 Card Maker खोलें</a>
      <a class="btn b-gold" href="/api/members.csv">⬇️ Excel (CSV) Download करें</a>
    </div>
  </div>

  <div class="stats">
    <div class="stat"><span>कुल Members (Total)</span><b id="tAll">0</b></div>
    <div class="stat"><span>लड़के (Male)</span><b id="tM">0</b></div>
    <div class="stat"><span>लड़कियाँ (Female)</span><b id="tF">0</b></div>
  </div>

  <div class="bar">
    <input id="q" placeholder="नाम, Member ID या Career खोजें...">
  </div>

  <div class="card">
    <table>
      <thead><tr><th>#</th><th>Member ID</th><th>Student Name</th><th>Gender</th><th>Career Dream</th><th>Skill Focus</th><th>Saved Time</th></tr></thead>
      <tbody id="rows"><tr><td colspan="7" class="empty">Loading...</td></tr></tbody>
    </table>
  </div>
  <div class="note">💾 सभी एंट्री अपने-आप इस फ़ोल्डर की <b>members_records.csv</b> (Excel) और <b>members_records.json</b> फ़ाइल में सेव हो रही हैं।</div>
</div>
<script>
let all = [];
function render(){
  const q = document.getElementById("q").value.trim().toLowerCase();
  const list = q ? all.filter(m => (m.name+m.id+m.role+m.goal).toLowerCase().includes(q)) : all;
  const tb = document.getElementById("rows");
  if (!list.length){ tb.innerHTML = '<tr><td colspan="7" class="empty">अभी कोई कार्ड नहीं बना है (या खोज से मेल नहीं मिला)।</td></tr>'; return; }
  tb.innerHTML = list.map((m, i) => `<tr>
    <td>${i+1}</td>
    <td><b>${m.id||""}</b></td>
    <td>${m.name||""}</td>
    <td><span class="pill ${m.gender==="Female"?"pf":"pm"}">${m.gender||"Male"}</span></td>
    <td>${m.role||""}</td>
    <td>${m.goal||""}</td>
    <td>${m.saved_at||m.joined||""}</td>
  </tr>`).join("");
}
async function load(){
  const r = await fetch("/api/members");
  const d = await r.json();
  all = d.members || [];
  document.getElementById("tAll").textContent = all.length;
  document.getElementById("tM").textContent = all.filter(m => m.gender !== "Female").length;
  document.getElementById("tF").textContent = all.filter(m => m.gender === "Female").length;
  document.getElementById("lanUrl").textContent = d.lan_url || location.origin;
  render();
}
document.getElementById("q").addEventListener("input", render);
load();
setInterval(load, 5000);
</script>
</body>
</html>"""


class TeamHandler(SimpleHTTPRequestHandler):
    """HTTP handler serving the 3D card, admin dashboard, and JSON/CSV API."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/" or path == "":
            self.path = "/Srishti_IT_Education_Team_Card.html"
            return super().do_GET()
        if path == "/admin":
            body = ADMIN_HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/api/members":
            with DB_LOCK:
                members = load_members()
            payload = json.dumps(
                {
                    "total": len(members),
                    "lan_url": f"http://{get_lan_ip()}:{PORT}",
                    "members": members,
                },
                ensure_ascii=False,
            ).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return
        if path == "/api/members.csv":
            with DB_LOCK:
                if not os.path.exists(CSV_DB):
                    write_databases(load_members())
                with open(CSV_DB, "rb") as f:
                    data = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/csv; charset=utf-8")
            self.send_header("Content-Disposition", 'attachment; filename="members_records.csv"')
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        return super().do_GET()

    def do_POST(self):
        path = self.path.split("?")[0]
        if path != "/api/members":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(min(length, 65536))
        try:
            entry = json.loads(raw.decode("utf-8"))
            if not isinstance(entry, dict) or not entry.get("name"):
                raise ValueError("Missing student name")
            total = upsert_member(entry)
            resp = json.dumps({"ok": True, "total": total}).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(resp)))
            self.end_headers()
            self.wfile.write(resp)
        except Exception as exc:
            resp = json.dumps({"ok": False, "error": str(exc)}).encode("utf-8")
            self.send_response(400)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(resp)))
            self.end_headers()
            self.wfile.write(resp)

    def log_message(self, fmt, *args):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {fmt % args}")


if __name__ == "__main__":
    with DB_LOCK:
        if not os.path.exists(JSON_DB) or not os.path.exists(CSV_DB):
            write_databases(load_members())
    ip = get_lan_ip()
    print("=" * 58)
    print("  SRISHTI IT EDUCATION TEAM - BACKEND SERVER RUNNING")
    print("=" * 58)
    print(f"  Card Maker (Laptop):  http://localhost:{PORT}")
    print(f"  Card Maker (Wi-Fi):   http://{ip}:{PORT}")
    print(f"  Admin Dashboard:      http://localhost:{PORT}/admin")
    print(f"  Saved Records File:   {CSV_DB}")
    print("=" * 58)
    if not os.environ.get("NO_BROWSER"):
        threading.Timer(1.0, lambda: webbrowser.open(f"http://localhost:{PORT}/admin")).start()
    ThreadingHTTPServer(("0.0.0.0", PORT), TeamHandler).serve_forever()
