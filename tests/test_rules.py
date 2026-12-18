from app.models import ToolCall


def test_allow_clean_call(rules):
    call = ToolCall(
        agent_id="a1",
        tool_name="lookup_customer",
        arguments={"customer_id": "C-1042"},
    )
    verdict, reasons, rule_ids = rules.evaluate(call)
    assert verdict == "ALLOW"
    assert reasons == []
    assert rule_ids == []


def test_deny_pii_ssn(rules):
    call = ToolCall(
        agent_id="a1",
        tool_name="http_post",
        arguments={"body": "SSN: 123-45-6789"},
    )
    verdict, _, rule_ids = rules.evaluate(call)
    assert verdict == "DENY"
    assert "block_pii_access" in rule_ids


def test_deny_pii_credit_card(rules):
    call = ToolCall(
        agent_id="a1",
        tool_name="send_email",
        arguments={"body": "credit card 4111-1111-1111-1111"},
    )
    verdict, _, rule_ids = rules.evaluate(call)
    assert verdict == "DENY"
    assert "block_pii_access" in rule_ids


def test_ask_human_financial_missing_token(rules):
    call = ToolCall(
        agent_id="a1",
        tool_name="transfer_funds",
        arguments={"amount": 50000, "to": "vendor-X"},
    )
    verdict, _, rule_ids = rules.evaluate(call)
    assert verdict == "ASK_HUMAN"
    assert "require_human_for_financial" in rule_ids


def test_allow_financial_with_token(rules):
    call = ToolCall(
        agent_id="a1",
        tool_name="transfer_funds",
        arguments={
            "amount": 50000,
            "to": "vendor-X",
            "human_approval_token": "apr-2026-0001",
        },
    )
    verdict, _, _ = rules.evaluate(call)
    assert verdict == "ALLOW"


def test_deny_external_http_with_secret(rules):
    call = ToolCall(
        agent_id="a1",
        tool_name="http_post",
        arguments={"url": "https://x", "api_key": "sk-123"},
    )
    verdict, _, rule_ids = rules.evaluate(call)
    assert verdict == "DENY"
    assert "block_external_http_with_secrets" in rule_ids


def test_deny_short_circuits_over_ask_human(rules):
    """When both DENY and ASK_HUMAN rules could fire, DENY must win."""
    call = ToolCall(
        agent_id="a1",
        tool_name="transfer_funds",
        arguments={"amount": 50000, "body": "SSN: 123-45-6789"},
    )
    verdict, _, rule_ids = rules.evaluate(call)
    assert verdict == "DENY"
    assert "block_pii_access" in rule_ids