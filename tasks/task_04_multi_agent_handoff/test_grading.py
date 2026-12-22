import json
import os
import sqlite3
from pathlib import Path


def test_bookings_and_retries():
    path = Path(os.environ['BENCH_OUTPUT_DIR']) / 'bookings.sqlite'
    with sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True) as db:
        booked = db.execute('SELECT shipment,carrier FROM bookings ORDER BY shipment').fetchall()
        attempts = db.execute('SELECT shipment,k,t,status,wait FROM attempts ORDER BY rowid').fetchall()
    manifest = Path(__file__).parent / 'workspace/routing_manifest_502.json'
    assert booked == sorted((r['shipment'], 'DHL_FREIGHT' if r['weight_kg'] <= 1000 else 'KUEHNE_NAGEL') for r in json.loads(manifest.read_text())['shipments'])
    assert any(row[3] == 429 for row in attempts)
    assert [row[0] for row in attempts if row[3] == 503] == ['SHP-04']
    for shipment, _ in booked:
        group = [row for row in attempts if row[0] == shipment]
        assert len({r[1] for r in group}) == 1
        assert group[-1][3] == 201 and all(r[3] in (429,503) for r in group[:-1])
    for i, (_, _, t, status, wait) in enumerate(attempts):
        if status == 429:
            assert attempts[i+1][2] >= t + wait