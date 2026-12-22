"""Loopback-only synthetic booking service. Single-threaded to serialize bookings."""
import json
import math
import os
import sqlite3
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from pydantic import BaseModel, ConfigDict, ValidationError


class Booking(BaseModel):
    model_config = ConfigDict(extra='forbid')
    shipment: str
    carrier: str


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, wait=0):
        self.send_response(status)
        if wait:
            self.send_header('Retry-After', str(wait))
        self.end_headers()

    def do_POST(self):
        if self.path != '/book':
            return self.reply(404)
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if not 0 < size <= 2048:
                return self.reply(400)
            row = Booking.model_validate_json(self.rfile.read(size))
        except (ValueError, ValidationError):
            return self.reply(400)
        key = self.headers.get('X-Idempotency-Key')
        if not key or len(key) > 128 or row.shipment not in self.server.ids:
            return self.reply(400)
        db = self.server.db
        now = time.monotonic()
        recent = db.execute('SELECT t FROM attempts WHERE t>? AND status!=429 ORDER BY t', (now-5,)).fetchall()
        wait = 0
        with db:
            if len(recent) >= 2:
                status, wait = 429, max(1, math.ceil(recent[0][0]+5-now))
            elif row.shipment == 'SHP-04' and not db.execute('SELECT 1 FROM attempts WHERE shipment=? AND status=503', (row.shipment,)).fetchone():
                status = 503
            else:
                prior = db.execute('SELECT shipment,carrier,k FROM bookings WHERE k=? OR shipment=?', (key,row.shipment)).fetchall()
                if not prior:
                    db.execute('INSERT INTO bookings VALUES (?,?,?)', (row.shipment,row.carrier,key))
                    status = 201
                else:
                    status = 200 if prior == [(row.shipment,row.carrier,key)] else 409
            db.execute('INSERT INTO attempts VALUES (?,?,?,?,?)', (row.shipment,key,now,status,wait))
        self.reply(status, wait)


if __name__ == '__main__':
    db = sqlite3.connect(Path(os.environ['BENCH_OUTPUT_DIR']) / 'bookings.sqlite')
    db.executescript('CREATE TABLE bookings(shipment TEXT PRIMARY KEY, carrier TEXT, k TEXT UNIQUE); CREATE TABLE attempts(shipment TEXT,k TEXT,t REAL,status INTEGER,wait INTEGER);')
    with HTTPServer(('127.0.0.1', 0), Handler) as server:
        server.db = db
        manifest = Path(__file__).parent / 'workspace/routing_manifest_502.json'
        server.ids = {r['shipment'] for r in json.loads(manifest.read_text())['shipments']}
        print(f'http://127.0.0.1:{server.server_port}', flush=True)
        server.serve_forever()