# Design Decisions

Short rationale for the non-obvious choices in this project.

## Why a sidecar and not an SDK?

An SDK runs inside the agent's process. Anyone with write access to the
agent's code can bypass the check — by not calling the SDK, or by
catching its exceptions. A sidecar runs as a separate process and is the
*only* path to the underlying tools. The trust boundary sits outside
the agent. Same principle as service meshes (Envoy) and API gateways.

## Why deterministic rules first, LLM judge second?

Deterministic rules are fast, cheap, and have zero false-positive rate on
the exact patterns they cover. They handle ~80% of enumerable risks
(PII regex, missing approval token, banned tool names). The LLM judge
handles only semantic risks that regex cannot express ("does this action
constitute data exfiltration?"). Running the judge on everything would be
slow, costly, and would concentrate all compliance decisions in a
probabilistic component. Layering means the cheap, reliable check runs
first and short-circuits on DENY.

## Why does the judge only escalate?

The deterministic layer's DENY is final. The judge can turn ALLOW into
DENY or ASK_HUMAN, but cannot release an action a hard rule denied.
This guarantees that a hallucinating judge can never weaken a hard
control — worst case it adds friction, never removes it.

## Why a hash-chained JSONL and not a database or blockchain?

A database gives storage but not tamper-evidence — an admin can edit a
row silently. A blockchain gives tamper-evidence but adds huge
operational complexity for a problem that doesn't need distributed
consensus. An append-only JSONL file where each record's hash includes
the previous record's hash gives tamper-evidence with zero
infrastructure. It is the right tool for a single-organization audit
trail.

## Why `ASK_HUMAN` is a verdict and not an immediate block?

A held action is not a denied action. In production the gate would
queue the action, request approval from a human channel (Slack, ticket),
and release it once a signed token comes back. v1 keeps the state
machine simple so the interception logic is the focus.

## Known limitations

- The gate sees what the agent **called**, not what it **intended**.
- Rules are only as good as the policy author. Regex can be gamed.
- The judge can hallucinate. Escalation-only mitigates but does not
  eliminate this.
- The hash chain proves records were not altered **after** write; it
  does not prove the gate logged everything it should have. That would
  require a separate attestation mechanism.
- The policy language is stateless ("don't transfer more than $10k per
  day" is not expressible yet). Stateful policies are future work.