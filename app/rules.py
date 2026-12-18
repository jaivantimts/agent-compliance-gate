import re
from pathlib import Path
import yaml

from .models import ToolCall


class RuleEngine:
    """Deterministic policy evaluator. Reads a YAML policy file once at init."""

    def __init__(self, policy_path: str = "policies/default.yaml"):
        raw = yaml.safe_load(Path(policy_path).read_text(encoding="utf-8"))
        self.rules: list[dict] = raw.get("rules", [])

    def evaluate(self, call: ToolCall) -> tuple[str, list[str], list[str]]:
        """Return (verdict, reasons, rule_ids).

        Precedence: DENY > ASK_HUMAN > ALLOW.
        A DENY short-circuits immediately (no later rule can downgrade it).
        """
        reasons: list[str] = []
        rule_ids: list[str] = []
        verdict = "ALLOW"

        flat_args = " ".join(f"{k}={v}" for k, v in call.arguments.items())

        for rule in self.rules:
            m = rule.get("match", {})
            if not self._match_tool(call.tool_name, m.get("tool", ".*")):
                continue

            hit = False
            if "arg_pattern" in m and re.search(m["arg_pattern"], flat_args):
                hit = True
            if "arg_missing" in m and m["arg_missing"] not in call.arguments:
                hit = True
            if not hit:
                continue

            reasons.append(rule.get("description", ""))
            rule_ids.append(rule.get("id", ""))

            rule_verdict = rule.get("verdict", "ASK_HUMAN")
            if rule_verdict == "DENY":
                return "DENY", reasons, rule_ids
            if rule_verdict == "ASK_HUMAN":
                verdict = "ASK_HUMAN"

        return verdict, reasons, rule_ids

    @staticmethod
    def _match_tool(tool: str, pattern: str) -> bool:
        try:
            return re.fullmatch(pattern, tool) is not None
        except re.error:
            return False