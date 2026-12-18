import sys
from pathlib import Path

import httpx
import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.gate import ComplianceGate
from app.ledger import AuditLedger
from app.rules import RuleEngine


@pytest.fixture
def rules():
    return RuleEngine(str(ROOT / "policies" / "default.yaml"))


@pytest.fixture
def temp_ledger(tmp_path):
    return AuditLedger(str(tmp_path / "ledger.jsonl"))


@pytest.fixture
async def client(tmp_path, monkeypatch):
    """Fresh gate + fresh ledger per test, isolated from project root."""
    import app.main as main_mod

    fresh_gate = ComplianceGate(use_judge=False)
    fresh_gate.ledger = AuditLedger(str(tmp_path / "ledger.jsonl"))
    monkeypatch.setattr(main_mod, "gate", fresh_gate)

    transport = httpx.ASGITransport(app=main_mod.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        yield c
