from typing import Any, Optional
from pydantic import BaseModel, Field


class ToolCall(BaseModel):
    agent_id: str = Field(..., min_length=1)
    tool_name: str = Field(..., min_length=1)
    arguments: dict[str, Any] = Field(default_factory=dict)
    session_id: Optional[str] = None


class GateVerdict(BaseModel):
    verdict: str          # ALLOW | DENY | ASK_HUMAN
    reasons: list[str]
    rule_ids: list[str]
    audit_hash: str
    judge_used: bool = False