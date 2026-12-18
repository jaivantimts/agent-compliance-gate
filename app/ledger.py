import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock

GENESIS_HASH = "0" * 64


class AuditLedger:
    """Append-only hash-chained audit log.

    Each record's hash = SHA256(prev_hash + canonical_json(record_without_hash)).
    Tampering with any record breaks the chain from that point forward.
    """

    def __init__(self, path: str = "compliance.ledger.jsonl"):
        self.path = Path(path)
        self._lock = Lock()
        self._seq, self.prev_hash = self._load_tail()

    def _load_tail(self) -> tuple[int, str]:
        if not self.path.exists():
            return 0, GENESIS_HASH
        lines = self.path.read_text(encoding="utf-8").strip().splitlines()
        if not lines:
            return 0, GENESIS_HASH
        last = json.loads(lines[-1])
        return last["seq"], last["hash"]

    def append(self, payload: dict) -> str:
        with self._lock:
            self._seq += 1
            record = {
                "seq": self._seq,
                "ts": datetime.now(timezone.utc).isoformat(),
                "payload": payload,
                "prev_hash": self.prev_hash,
            }
            canonical = json.dumps(record, sort_keys=True, separators=(",", ":"))
            digest = hashlib.sha256(
                (self.prev_hash + canonical).encode("utf-8")
            ).hexdigest()
            record["hash"] = digest
            with self.path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(record, sort_keys=True) + "\n")
            self.prev_hash = digest
            return digest

    @classmethod
    def verify_file(cls, path: str = "compliance.ledger.jsonl") -> bool:
        """Walk the chain and raise ValueError on the first tampered record."""
        p = Path(path)
        if not p.exists():
            return True
        lines = p.read_text(encoding="utf-8").strip().splitlines()
        prev = GENESIS_HASH
        for i, line in enumerate(lines, 1):
            rec = json.loads(line)
            stored = rec.pop("hash")
            canonical = json.dumps(rec, sort_keys=True, separators=(",", ":"))
            calc = hashlib.sha256((prev + canonical).encode("utf-8")).hexdigest()
            if calc != stored:
                raise ValueError(
                    f"hash chain broken at seq {i} "
                    f"(stored {stored[:8]}..., calc {calc[:8]}...)"
                )
            prev = stored
        return True