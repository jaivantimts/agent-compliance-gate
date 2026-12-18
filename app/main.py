import os
from fastapi import FastAPI

from .gate import ComplianceGate
from .models import GateVerdict, ToolCall

app = FastAPI(
    title="Agent Compliance Gate",
    version="0.1.0",
    description="Runtime compliance sidecar for AI agents.",
)

_use_judge = os.getenv("USE_JUDGE", "false").lower() == "true"
gate = ComplianceGate(use_judge=_use_judge)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "judge_enabled": gate.judge is not None}


@app.post("/intercept", response_model=GateVerdict)
async def intercept(call: ToolCall) -> GateVerdict:
    return await gate.intercept(call)