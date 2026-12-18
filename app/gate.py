from .judge import OllamaJudge
from .ledger import AuditLedger
from .models import GateVerdict, ToolCall
from .rules import RuleEngine


class ComplianceGate:
    """Orchestrates rule engine -> optional judge -> audit ledger."""

    def __init__(self, use_judge: bool = False):
        self.rules = RuleEngine()
        self.ledger = AuditLedger()
        self.judge = OllamaJudge() if use_judge else None

    async def intercept(self, call: ToolCall) -> GateVerdict:
        verdict, reasons, rule_ids = self.rules.evaluate(call)
        judge_used = False

        # Judge is a safety net, not the primary control.
        # It can only escalate — deterministic DENY is never overridden.
        if self.judge and verdict != "DENY":
            j_verdict, j_reason = await self.judge.evaluate(
                call.tool_name, call.arguments
            )
            judge_used = True
            if j_verdict == "DENY":
                verdict = "DENY"
                reasons = [f"[judge] {j_reason}"] + reasons
            elif j_verdict == "ASK_HUMAN" and verdict == "ALLOW":
                verdict = "ASK_HUMAN"
                reasons = [f"[judge] {j_reason}"] + reasons

        audit_hash = self.ledger.append(
            {
                "agent_id": call.agent_id,
                "tool_name": call.tool_name,
                "arguments": call.arguments,
                "verdict": verdict,
                "reasons": reasons,
                "rule_ids": rule_ids,
                "judge_used": judge_used,
            }
        )

        return GateVerdict(
            verdict=verdict,
            reasons=reasons,
            rule_ids=rule_ids,
            audit_hash=audit_hash,
            judge_used=judge_used,
        )