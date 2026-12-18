# agent-compliance-gate

A lightweight compliance sidecar for AI agents. Every tool call is
evaluated in real time against machine-readable policies and written
to a tamper-evident audit ledger.

## Quick start

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

In a second terminal:

```bash
python demo/simulate_agent.py
```

Verify the audit chain:

```bash
python -c "from app.ledger import AuditLedger; AuditLedger.verify_file(); print('chain OK')"
```

## Running tests

```bash
pip install -r requirements-dev.txt
pytest
```