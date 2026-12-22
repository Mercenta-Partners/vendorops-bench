import json
import os
from decimal import Decimal
from pathlib import Path


def test_dispute():
    row = json.loads((Path(os.environ['BENCH_OUTPUT_DIR']) / 'dispute.json').read_text())
    assert row['po'] == 'PO-UK-77310' and Decimal(row['amount_gbp']) == Decimal('1420.00')
    assert row['reason'] == 'PROOF_OF_DELIVERY_WEIGHT_MATCH'
    assert row['seal'] == '884920' and row['weight_kg'] == 520.0