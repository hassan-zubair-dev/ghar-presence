# Ghar Presence — apna system, bina node / bina chip ke.
# Kaam: laptop se ghar ke WiFi pe connected devices (phone) check karta hai
# aur batata hai kaun ghar pe hai. Dashboard: http://localhost:8000
# Sirf stdlib (Python 3) — koi install nahi chahiye.
# NOTE: ye batata hai KAUN ghar pe hai, ye NAHI batata ke kis kamre me hai —
# kamre wali sensing bina node ke mumkin nahi.

import json
import os
import platform
import re
import socket
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BASE = os.path.dirname(os.path.abspath(__file__))
DEVICES_FILE = os.path.join(BASE, "devices.json")
STATUS_FILE = os.path.join(BASE, "status.json")
SCAN_INTERVAL = 60          # har 60 second me dobara check
HOME_TIMEOUT = 180          # 3 minute se nazar na aaye to "Bahar"
PORT = 8000

state = {"last_scan": None, "devices": [], "unknown": []}
state_lock = threading.Lock()


def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}", flush=True)


def load_devices():
    try:
        with open(DEVICES_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        out = {}
        for d in data:
            mac = d.get("mac", "").lower().replace("-", ":")
            if mac:
                out[mac] = d.get("name", mac)
        return out
    except Exception as e:
        log(f"devices.json nahi parhi: {e}")
        return {}


def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return None


def subnet_base(ip):
    # 192.168.1.45 -> 192.168.1.
    parts = ip.split(".")
    return ".".join(parts[:3]) + "."


def ping_one(ip):
    system = platform.system()
    try:
        if system == "Windows":
            cmd = ["ping", "-n", "1", "-w", "200", ip]
        else:
            cmd = ["ping", "-c", "1", "-W", "1", ip]
        subprocess.run(cmd, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, timeout=3)
    except Exception:
        pass


def ping_sweep(base):
    with ThreadPoolExecutor(max_workers=50) as ex:
        list(ex.map(ping_one, [f"{base}{i}" for i in range(1, 255)]))


def read_arp():
    """Returns {mac: ip} — Windows 'arp -a' aur Linux 'ip neigh' dono."""
    found = {}
    system = platform.system()
    try:
        if system == "Windows":
            out = subprocess.run(["arp", "-a"], capture_output=True,
                                 text=True, timeout=10).stdout
            for line in out.splitlines():
                m = re.search(r"(\d+\.\d+\.\d+\.\d+)\s+([0-9a-fA-F-]{17})\s+",
                              line)
                if m:
                    found[m.group(2).lower().replace("-", ":")] = m.group(1)
        else:
            try:
                out = subprocess.run(["ip", "neigh"], capture_output=True,
                                     text=True, timeout=10).stdout
                for line in out.splitlines():
                    m = re.search(
                        r"(\d+\.\d+\.\d+\.\d+).*?lladdr\s+([0-9a-fA-F:]{17})",
                        line)
                    if m:
                        found[m.group(2).lower()] = m.group(1)
            except FileNotFoundError:
                out = subprocess.run(["arp", "-n"], capture_output=True,
                                     text=True, timeout=10).stdout
                for line in out.splitlines():
                    m = re.search(
                        r"(\d+\.\d+\.\d+\.\d+)\s+\S+\s+([0-9a-fA-F:]{17})",
                        line)
                    if m:
                        found[m.group(2).lower()] = m.group(1)
    except Exception as e:
        log(f"ARP parhne me masla: {e}")
    return found


def do_scan():
    known = load_devices()
    ip = get_local_ip()
    if not ip:
        log("WiFi/IP nahi mila — laptop WiFi pe hai?")
        return
    base = subnet_base(ip)
    log(f"Scan: {base}0/24 ...")
    ping_sweep(base)
    arp = read_arp()
    now = datetime.now()
    now_s = now.strftime("%Y-%m-%d %H:%M:%S")
    devices = []
    unknown = []
    for mac, dip in arp.items():
        if mac in known:
            devices.append({"name": known[mac], "mac": mac, "ip": dip,
                            "last_seen": now_s})
        else:
            unknown.append({"mac": mac, "ip": dip, "last_seen": now_s})
    # purani state se last_seen barkarar rakho (jo ab nazar na aaye)
    with state_lock:
        old = {d["mac"]: d for d in state["devices"]}
        for d in devices:
            old[d["mac"]] = d
        state["devices"] = list(old.values())
        state["unknown"] = unknown
        state["last_scan"] = now_s
    try:
        with open(STATUS_FILE, "w", encoding="utf-8") as f:
            json.dump({"last_scan": now_s, "devices": state["devices"],
                       "unknown": unknown}, f, ensure_ascii=False, indent=2)
    except Exception:
        pass
    log(f"Scan khatam: {len(devices)} pehchane, {len(unknown)} anjan device.")


def scanner_loop():
    while True:
        try:
            do_scan()
        except Exception as e:
            log(f"Scan error: {e}")
        time.sleep(SCAN_INTERVAL)


DASHBOARD = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ghar Presence</title>
<style>
body{font-family:Arial,sans-serif;background:#0d1b2e;color:#fff;margin:0;padding:20px}
h1{color:#22c55e}.card{background:#152a45;border-radius:12px;padding:16px;margin:10px 0}
.home{border-left:6px solid #22c55e}.away{border-left:6px solid #888}
.name{font-size:20px;font-weight:bold}.st{font-size:15px;margin-top:4px}
.small{color:#aaa;font-size:13px}button{background:#22c55e;color:#000;border:0;
padding:10px 18px;border-radius:8px;font-size:16px;cursor:pointer}
</style></head><body>
<h1>&#127968; Ghar Presence</h1>
<div class="small">Kaun ghar pe hai — WiFi se (bina node, bina chip)</div>
<div class="small" id="scan"></div>
<button onclick="scan()">Abhi Check Karo</button>
<div id="list"></div>
<h2>Anjan Devices</h2>
<div class="small">In ko pehchan ke devices.json me naam likh do, phir ye bhi list me aayen ge.</div>
<div id="unk"></div>
<script>
async function load(){
  const r = await fetch('/api/status'); const j = await r.json();
  document.getElementById('scan').textContent = 'Aakhri check: ' + (j.last_scan || '-');
  const now = Date.now();
  let html = '';
  for (const d of j.devices){
    const seen = new Date(d.last_seen.replace(' ', 'T')).getTime();
    const home = (now - seen) < 180000;
    html += '<div class="card ' + (home ? 'home' : 'away') + '"><div class="name">' + d.name + '</div>'
      + '<div class="st">' + (home ? '&#9989; Ghar pe hai' : '&#9675; Bahar') + '</div>'
      + '<div class="small">Aakhri baar: ' + d.last_seen + ' &nbsp; IP: ' + d.ip + '</div></div>';
  }
  document.getElementById('list').innerHTML = html || '<p>Abhi koi pehchana device nahi.</p>';
  let u = '';
  for (const d of j.unknown){
    u += '<div class="card"><div class="small">' + d.mac + ' &nbsp; IP: ' + d.ip + '</div></div>';
  }
  document.getElementById('unk').innerHTML = u || '<p class="small">Koi anjan device nahi.</p>';
}
async function scan(){ await fetch('/api/scan', {method:'POST'}); setTimeout(load, 4000); }
load(); setInterval(load, 30000);
</script></body></html>
"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/status":
            with state_lock:
                payload = {"last_scan": state["last_scan"],
                           "devices": state["devices"],
                           "unknown": state["unknown"]}
            body = json.dumps(payload, ensure_ascii=False).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            body = DASHBOARD.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    def do_POST(self):
        if self.path == "/api/scan":
            threading.Thread(target=do_scan, daemon=True).start()
            self.send_response(200)
            self.send_header("Content-Length", "2")
            self.end_headers()
            self.wfile.write(b"{}")
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print("Ghar Presence chal raha hai: http://localhost:8000", flush=True)
    print("Band karne ke liye Ctrl+C dabao.", flush=True)
    threading.Thread(target=scanner_loop, daemon=True).start()
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
