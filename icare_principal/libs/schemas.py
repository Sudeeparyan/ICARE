"""Core data schemas for ICARE Principal multi-agent system."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum
from typing import Any

from pydantic import BaseModel, Field, ConfigDict


class Role(IntEnum):
    """Vehicle role in cooperative driving scenario."""

    FOLLOWER = 0
    LEADER = 1
    MERGE_REQUESTER = 2
    YIELD = 3
    EMERGENCY = 4


class VehicleState(BaseModel):
    """Individual vehicle state representation."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    id: int
    x: float = Field(description="X position in meters")
    y: float = Field(description="Y position in meters")
    heading: float = Field(description="Heading angle in radians")
    velocity: float = Field(description="Speed in m/s")
    acceleration: float = Field(default=0.0, description="Acceleration in m/s^2")
    lane_id: int = Field(default=0, description="Current lane identifier")


class NeighborTrack(BaseModel):
    """Tracked neighbor vehicle information."""

    vehicle: VehicleState
    relative_distance: float = Field(description="Distance to ego vehicle in meters")
    relative_velocity: float = Field(description="Relative velocity in m/s")
    last_update_ms: int = Field(description="Unix timestamp of last update")


class QosMeta(BaseModel):
    """Quality of Service metadata for A2A messages."""

    rtt_ms: int = Field(ge=0, le=65535, description="Round-trip time in milliseconds")
    loss_pct: int = Field(ge=0, le=100, description="Packet loss percentage")
    jitter_ms: int = Field(ge=0, le=65535, description="Jitter in milliseconds")


@dataclass(slots=True)
class Intent:
    """A2A intent message (optimized for serialization)."""

    agent_id: int
    role: int  # Role enum value
    latent_q: bytes  # Quantized latent vector
    seq: int
    ts_unix_ms: int
    qos: QosMeta
    sig: bytes = field(default=b"")

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "agent_id": self.agent_id,
            "role": self.role,
            "latent_q": self.latent_q.hex(),
            "seq": self.seq,
            "ts_unix_ms": self.ts_unix_ms,
            "qos": self.qos.model_dump(),
            "sig": self.sig.hex(),
        }
