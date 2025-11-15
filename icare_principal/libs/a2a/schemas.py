"""A2A message schemas and validation."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

from ..schemas import QosMeta


@dataclass(slots=True)
class Intent:
    """Agent-to-Agent intent message.

    Compact representation for Role + Latent vector with QoS metadata.
    Designed for low-latency, high-frequency inter-agent communication.
    """

    agent_id: int
    role: int  # 0=Follower, 1=Leader, 2=MergeRequester, 3=Yield, 4=Emergency
    latent_q: bytes  # Quantized latent vector
    seq: int  # Monotonic sequence number
    ts_unix_ms: int  # Unix timestamp in milliseconds
    qos: QosMeta
    sig: bytes = field(default=b"")

    def __post_init__(self) -> None:
        """Validate message fields."""
        if self.agent_id < 0:
            raise ValueError(f"Invalid agent_id: {self.agent_id}")
        if not 0 <= self.role <= 4:
            raise ValueError(f"Invalid role: {self.role}")
        if self.seq < 0:
            raise ValueError(f"Invalid seq: {self.seq}")
        if self.ts_unix_ms < 0:
            raise ValueError(f"Invalid timestamp: {self.ts_unix_ms}")

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "agent_id": self.agent_id,
            "role": self.role,
            "latent_q": self.latent_q.hex(),
            "seq": self.seq,
            "ts_unix_ms": self.ts_unix_ms,
            "qos": self.qos.model_dump(),
            "sig": self.sig.hex() if self.sig else "",
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Intent:
        """Create Intent from dictionary."""
        return cls(
            agent_id=data["agent_id"],
            role=data["role"],
            latent_q=bytes.fromhex(data["latent_q"]),
            seq=data["seq"],
            ts_unix_ms=data["ts_unix_ms"],
            qos=QosMeta(**data["qos"]),
            sig=bytes.fromhex(data["sig"]) if data.get("sig") else b"",
        )

    def is_stale(self, max_age_ms: int = 500) -> bool:
        """Check if message is stale based on timestamp."""
        current_ms = int(time.time() * 1000)
        age_ms = current_ms - self.ts_unix_ms
        return age_ms > max_age_ms

    def clock_skew_ms(self) -> int:
        """Calculate clock skew from current time."""
        current_ms = int(time.time() * 1000)
        return abs(current_ms - self.ts_unix_ms)


def validate_intent(intent: Intent, max_clock_skew_ms: int = 250) -> tuple[bool, str]:
    """Validate intent message.

    Args:
        intent: Intent message to validate
        max_clock_skew_ms: Maximum allowed clock skew in milliseconds

    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check clock skew
    skew = intent.clock_skew_ms()
    if skew > max_clock_skew_ms:
        return False, f"Clock skew too large: {skew}ms > {max_clock_skew_ms}ms"

    # Check signature exists
    if not intent.sig or len(intent.sig) != 64:
        return False, f"Invalid signature length: {len(intent.sig)}"

    # Check latent vector size
    if not intent.latent_q:
        return False, "Empty latent vector"

    return True, ""
