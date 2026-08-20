"""
FLAMANGO izleme paneli - localhost HTTP sunucusu.

Yalniz 127.0.0.1'de dinler (süreç kuralı gereği: uretime/disariya acilmaz).
Iki uc nokta:
  GET /              -> index.html (statik)
  GET /api/anlik-goruntu -> veri_katmani.anlik_goruntu() JSON cikti
"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from veri_katmani import anlik_goruntu

DIZIN = Path(__file__).resolve().parent


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self._dosya_sun(DIZIN / "index.html", "text/html; charset=utf-8")
        elif self.path == "/api/anlik-goruntu":
            try:
                veri = anlik_goruntu()
                gövde = json.dumps(veri, ensure_ascii=False).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(gövde)))
                self.end_headers()
                self.wfile.write(gövde)
            except Exception as e:
                hata = json.dumps({"hata": str(e)}).encode("utf-8")
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(hata)))
                self.end_headers()
                self.wfile.write(hata)
        else:
            self.send_response(404)
            self.end_headers()

    def _dosya_sun(self, yol, icerik_tipi):
        if not yol.exists():
            self.send_response(404)
            self.end_headers()
            return
        veri = yol.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", icerik_tipi)
        self.send_header("Content-Length", str(len(veri)))
        self.end_headers()
        self.wfile.write(veri)


def calistir(port=8765):
    sunucu = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"FLAMANGO panel: http://127.0.0.1:{port} (yalniz localhost)")
    sunucu.serve_forever()


if __name__ == "__main__":
    calistir()
