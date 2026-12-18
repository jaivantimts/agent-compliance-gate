import json

import pytest

from app.ledger import AuditLedger, GENESIS_HASH


def test_first_record_uses_genesis(temp_ledger, tmp_path):
    h = temp_ledger.append({"x": 1})
    rec = json.loads((tmp_path / "ledger.jsonl").read_text().splitlines()[0])
    assert rec["prev_hash"] == GENESIS_HASH
    assert rec["hash"] == h


def test_chain_links_records(temp_ledger, tmp_path):
    h1 = temp_ledger.append({"x": 1})
    h2 = temp_ledger.append({"x": 2})
    lines = (tmp_path / "ledger.jsonl").read_text().splitlines()
    rec1, rec2 = json.loads(lines[0]), json.loads(lines[1])
    assert rec2["prev_hash"] == h1
    assert rec1["hash"] != rec2["hash"]
    assert h1 != h2


def test_verify_passes_on_clean_chain(temp_ledger, tmp_path):
    temp_ledger.append({"x": 1})
    temp_ledger.append({"x": 2})
    temp_ledger.append({"x": 3})
    assert AuditLedger.verify_file(str(tmp_path / "ledger.jsonl")) is True


def test_verify_detects_tamper(temp_ledger, tmp_path):
    temp_ledger.append({"x": 1})
    temp_ledger.append({"x": 2})
    temp_ledger.append({"x": 3})

    path = tmp_path / "ledger.jsonl"
    lines = path.read_text().splitlines()
    rec = json.loads(lines[1])
    rec["payload"]["x"] = 999
    lines[1] = json.dumps(rec, sort_keys=True)
    path.write_text("\n".join(lines) + "\n")

    with pytest.raises(ValueError, match="hash chain broken at seq 2"):
        AuditLedger.verify_file(str(path))


def test_reload_resumes_from_tail(tmp_path):
    path = tmp_path / "ledger.jsonl"
    a = AuditLedger(str(path))
    a.append({"x": 1})
    a.append({"x": 2})
    tail = a.prev_hash

    b = AuditLedger(str(path))
    assert b.prev_hash == tail
    assert b._seq == 2
    b.append({"x": 3})
    assert AuditLedger.verify_file(str(path)) is True
