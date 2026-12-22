import json
import os
from pathlib import Path


def test_decisions():
    rows = json.loads((Path(os.environ['BENCH_OUTPUT_DIR']) / 'decisions.json').read_text())
    assert rows == {'SKU-A': 'APPROVED', 'SKU-B': 'REJECTED', 'SKU-C': 'CONDITIONAL_HOLD'}