import json
import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from .gate import ComplianceGate
from .models import GateVerdict, ToolCall

app = FastAPI(
    title="Agent Compliance Gate",
    version="0.1.0",
    description="Runtime compliance sidecar for AI agents.",
)

_use_judge = os.getenv("USE_JUDGE", "false").lower() == "true"
gate = ComplianceGate(use_judge=_use_judge)

STATIC_DIR = Path(__file__).parent / "static"


@app.get("/", include_in_schema=False)
async def root() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "judge_enabled": gate.judge is not None}


@app.post("/intercept", response_model=GateVerdict)
async def intercept(call: ToolCall) -> GateVerdict:
    return await gate.intercept(call)


@app.get("/policies")
async def policies() -> dict:
    return {"rules": gate.rules.rules}


@app.get("/ledger")
async def ledger(limit: int = 20) -> dict:
    path = gate.ledger.path
    if not path.exists():
        return {"entries": []}
    lines = path.read_text(encoding="utf-8").strip().splitlines()
    entries = []
    for line in lines[-limit:]:
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    entries.reverse()
    return {"entries": entries}