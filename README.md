# agent-compliance-gate

A lightweight compliance sidecar for AI agents. Every tool call is
evaluated in real time against machine-readable policies and written
to a tamper-evident audit ledger.

## Live demo

**https://agent-compliance-gate.onrender.com**

```bash
curl https://agent-compliance-gate.onrender.com/health

curl -X POST https://agent-compliance-gate.onrender.com/intercept \
  -H "Content-Type: application/json" \
  -d '{"agent_id":"demo","tool_name":"http_post","arguments":{"body":"SSN: 123-45-6789"}}'
```

> Free tier spins down after 15 min of inactivity — the first request may take 30–60s to wake.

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