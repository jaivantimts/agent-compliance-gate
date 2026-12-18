async def test_health(client):
    r = await client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["judge_enabled"] is False


async def test_intercept_allow(client):
    r = await client.post(
        "/intercept",
        json={
            "agent_id": "test",
            "tool_name": "lookup_customer",
            "arguments": {"customer_id": "C-1"},
        },
    )
    assert r.status_code == 200
    body = r.json()
    assert body["verdict"] == "ALLOW"
    assert body["rule_ids"] == []
    assert len(body["audit_hash"]) == 64


async def test_intercept_denies_pii(client):
    r = await client.post(
        "/intercept",
        json={
            "agent_id": "test",
            "tool_name": "http_post",
            "arguments": {"body": "SSN: 123-45-6789"},
        },
    )
    body = r.json()
    assert body["verdict"] == "DENY"
    assert "block_pii_access" in body["rule_ids"]


async def test_intercept_asks_human_for_financial(client):
    r = await client.post(
        "/intercept",
        json={
            "agent_id": "test",
            "tool_name": "transfer_funds",
            "arguments": {"amount": 100, "to": "vendor"},
        },
    )
    body = r.json()
    assert body["verdict"] == "ASK_HUMAN"
    assert "require_human_for_financial" in body["rule_ids"]


async def test_intercept_rejects_empty_agent_id(client):
    r = await client.post(
        "/intercept",
        json={
            "agent_id": "",
            "tool_name": "lookup_customer",
            "arguments": {},
        },
    )
    assert r.status_code == 422
