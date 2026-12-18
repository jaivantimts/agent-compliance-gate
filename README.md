# agent-compliance-gate

A lightweight compliance sidecar for AI agents. Every tool call is
evaluated in real time against machine-readable policies and written
to a tamper-evident audit ledger.

## Quick start

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000