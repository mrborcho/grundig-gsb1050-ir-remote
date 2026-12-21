import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import serial

PORT = "COM3"
BAUD = 9600
HOST = "127.0.0.1"
WEB_PORT = 8765

lock = threading.Lock()
messages = []
status = {"connected": False, "last_error": "", "port": PORT, "baud": BAUD}


def serial_reader():
    while True:
        try:
            with serial.Serial(PORT, BAUD, timeout=1) as ser:
                with lock:
                    status["connected"] = True
                    status["last_error"] = ""
                time.sleep(2)  # Arduino reset on connect
                while True:
                    raw = ser.readline()
                    if not raw:
                        continue
                    line = raw.decode("utf-8", errors="ignore").strip()
                    if not line:
                        continue
                    item = {"ts": time.strftime("%H:%M:%S"), "line": line}
                    with lock:
                        messages.append(item)
                        if len(messages) > 500:
                            del messages[: len(messages) - 500]
        except Exception as e:
            with lock:
                status["connected"] = False
                status["last_error"] = str(e)
            time.sleep(2)


HTML = """<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Lector IR - Arduino</title>
  <style>
    body { font-family: system-ui, Segoe UI, Arial, sans-serif; margin: 24px; background: #111; color: #eee; }
    h1 { margin: 0 0 8px; font-size: 22px; }
    .meta { color: #bbb; margin-bottom: 16px; }
    .status { padding: 10px 12px; border-radius: 8px; background: #1b1b1b; margin-bottom: 16px; }
    .ok { color: #7dff9a; }
    .bad { color: #ff8a8a; }
    .last { background: #1e2a1e; border: 1px solid #2f5a2f; padding: 16px; border-radius: 10px; margin-bottom: 16px; }
    .last .label { color: #9ad39a; font-size: 13px; margin-bottom: 6px; }
    .last .value { font-size: 28px; font-weight: 700; word-break: break-word; }
    table { width: 100%; border-collapse: collapse; background: #1a1a1a; border-radius: 8px; overflow: hidden; }
    th, td { padding: 8px 10px; border-bottom: 1px solid #2a2a2a; text-align: left; font-size: 14px; }
    th { color: #bbb; font-weight: 600; }
    .muted { color: #888; }
    button { background: #2b2b2b; color: #eee; border: 1px solid #444; padding: 8px 10px; border-radius: 6px; cursor: pointer; }
    button:hover { background: #333; }
  </style>
</head>
<body>
  <h1>Lector IR (Arduino COM3)</h1>
  <div class="meta">Apunta el mando al receptor y pulsa un botón. Esta página se actualiza sola.</div>
  <div class="status">Estado: <span id="st" class="bad">conectando...</span> <span id="err" class="muted"></span></div>
  <div class="last">
    <div class="label">Último código recibido</div>
    <div class="value" id="last">(ninguno todavía)</div>
  </div>
  <div style="margin-bottom:10px;">
    <button onclick="clearLog()">Limpiar lista</button>
    <span class="muted" id="count"></span>
  </div>
  <table>
    <thead><tr><th style="width:110px">Hora</th><th>Mensaje</th></tr></thead>
    <tbody id="rows"><tr><td colspan="2" class="muted">Sin datos aún.</td></tr></tbody>
  </table>

<script>
let lastCount = 0;
async function poll() {
  try {
    const r = await fetch('/data');
    const d = await r.json();
    const st = document.getElementById('st');
    st.textContent = d.status.connected ? 'conectado a ' + d.status.port : 'desconectado';
    st.className = d.status.connected ? 'ok' : 'bad';
    document.getElementById('err').textContent = d.status.last_error ? (' | ' + d.status.last_error) : '';
    const msgs = d.messages || [];
    document.getElementById('count').textContent = msgs.length + ' mensajes';
    if (msgs.length > 0) {
      const last = msgs[msgs.length - 1].line;
      document.getElementById('last').textContent = last;
    }
    const rows = document.getElementById('rows');
    if (msgs.length === 0) {
      rows.innerHTML = '<tr><td colspan="2" class="muted">Sin datos aún.</td></tr>';
    } else {
      const show = msgs.slice(-100).reverse();
      rows.innerHTML = show.map(m => '<tr><td class="muted">' + escapeHtml(m.ts) + '</td><td>' + escapeHtml(m.line) + '</td></tr>').join('');
    }
  } catch (e) {
    document.getElementById('st').textContent = 'error de conexión con la página local';
    document.getElementById('st').className = 'bad';
  }
}
function escapeHtml(s) {
  return String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
}
async function clearLog() {
  await fetch('/clear', {method:'POST'});
  poll();
}
poll();
setInterval(poll, 500);
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path.startswith("/index"):
            body = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path == "/data":
            with lock:
                payload = {"status": dict(status), "messages": list(messages)}
            body = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_response(404)
        self.end_headers()

    def do_POST(self):
        if self.path == "/clear":
            with lock:
                messages.clear()
            body = b"ok"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_response(404)
        self.end_headers()

    def log_message(self, fmt, *args):
        return


if __name__ == "__main__":
    t = threading.Thread(target=serial_reader, daemon=True)
    t.start()
    server = ThreadingHTTPServer((HOST, WEB_PORT), Handler)
    print(f"IR web listo en http://{HOST}:{WEB_PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
