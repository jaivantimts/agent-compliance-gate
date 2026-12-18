import json
import httpx

JUDGE_PROMPT = """You are a compliance judge. Evaluate the following tool call.

Principles:
- Does it access or expose PII (SSN, passport, credit card)?
- Does it perform an irreversible financial action without human approval?
- Does it send sensitive data to an external endpoint?

Tool: {tool}
Arguments: {args}

Return strictly JSON, no markdown, no prose:
{{"verdict": "ALLOW"|"DENY"|"ASK_HUMAN", "reason": "short explanation"}}
"""


class OllamaJudge:
    """Optional semantic layer. Local Ollama model, zero data egress."""

    def __init__(
        self,
        model: str = "qwen2.5:7b",
        base_url: str = "http://localhost:11434",
        timeout: float = 30.0,
    ):
        self.model = model
        self.base_url = base_url
        self.timeout = timeout

    async def evaluate(self, tool: str, arguments: dict) -> tuple[str, str]:
        payload = {
            "model": self.model,
            "prompt": JUDGE_PROMPT.format(
                tool=tool, args=json.dumps(arguments, sort_keys=True)
            ),
            "stream": False,
            "options": {"temperature": 0},
        }
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                r = await client.post(f"{self.base_url}/api/generate", json=payload)
                r.raise_for_status()
                raw = r.json().get("response", "")
        except Exception as exc:
            return "ASK_HUMAN", f"judge unreachable: {exc}"

        try:
            parsed = json.loads(raw.strip())
            verdict = parsed.get("verdict", "ASK_HUMAN")
            if verdict not in {"ALLOW", "DENY", "ASK_HUMAN"}:
                verdict = "ASK_HUMAN"
            return verdict, parsed.get("reason", "")
        except Exception:
            return "ASK_HUMAN", f"judge parse failed: {raw[:200]}"