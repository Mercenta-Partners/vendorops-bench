import json
import os
from pathlib import Path

from jsonschema import Draft202012Validator


def test_ack():
    schema = Path(__file__).resolve().parents[2] / 'schemas/po_ack_schema.json'
    validator = Draft202012Validator(json.loads(schema.read_text()))
    validator.check_schema(validator.schema)
    row = json.loads((Path(os.environ['BENCH_OUTPUT_DIR']) / 'ack.json').read_text())
    validator.validate(row)
    assert row['po'] == '849201'
    assert sorted((r['sku'], r['accepted'], r['cases'], r['backordered']) for r in row['lines']) == [
        ('CLN-001', 456, 19, 44), ('CLN-002', 120, 10, 0)]