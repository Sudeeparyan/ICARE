"""Schemas for hierarchical agent communication via A2A bus."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum
from typing import Any, Optional

from pydantic import BaseModel, Field

from .libs.schemas import QosMeta, VehicleState, NeighborTrack


class AgentLevel(IntEnum):
    """Agent hierarchy level."""

    PRINCIPAL = 0  # Top-level orchestrator
    PARENT = 1  # Scenario coordinator
    CHILD = 2  # Task executor


class ScenarioType(IntEnum):
    """Driving scenario types handled by parent agents."""

    HIGHWAY = 0  # Highway/freeway driving
    URBAN = 1  # City/urban driving
    EMERGENCY = 2  # Emergency situations
    PARKING = 3  # Parking maneuvers
    INTERSECTION = 4  # Intersection handling


class TaskType(IntEnum):
    """Task types handled by child agents."""

    TRACKING = 0  # Vehicle tracking and state estimation
    PLANNING = 1  # Path and trajectory planning
    CONTROL = 2  # Low-level vehicle control
    PERCEPTION = 3  # Sensor fusion and perception
    SAFETY = 4  # Safety validation and CBF
    COMMUNICATION = 5  # V2V/V2X communication
    PREDICTION = 6  # Behavior prediction


class CommandPriority(IntEnum):
    """Command priority levels."""

    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4
    EMERGENCY = 5


@dataclass(slots=True)
class HierarchicalIntent:
    """Intent message for hierarchical agent communication via A2A."""

    sender_id: int  # Agent ID of sender
    sender_level: AgentLevel  # Hierarchy level of sender
    target_id: int  # Target agent ID (0 = broadcast)
    target_level: AgentLevel  # Target hierarchy level
    message_type: str  # Message type identifier
    payload: bytes  # Serialized message payload
    seq: int  # Sequence number
    ts_unix_ms: int  # Unix timestamp in milliseconds
    qos: QosMeta  # Quality of service metadata
    sig: bytes = field(default=b"")  # Digital signature

    @property
    def agent_id(self) -> int:
        """Alias for sender_id for A2A bus compatibility."""
        return self.sender_id

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "sender_id": self.sender_id,
            "sender_level": int(self.sender_level),
            "target_id": self.target_id,
            "target_level": int(self.target_level),
            "message_type": self.message_type,
            "payload": self.payload.hex(),
            "seq": self.seq,
            "ts_unix_ms": self.ts_unix_ms,
            "qos": self.qos.model_dump(),
            "sig": self.sig.hex(),
        }


class PrincipalCommand(BaseModel):
    """Command from Principal to Parent agents."""

    command_id: int
    scenario_type: ScenarioType
    priority: CommandPriority
    target_parent_id: Optional[int] = None  # None = all parents
    parameters: dict[str, Any] = Field(default_factory=dict)
    timeout_ms: int = Field(default=5000, description="Command timeout")
    timestamp_ms: int


class ParentTaskAssignment(BaseModel):
    """Task assignment from Parent to Child agents."""

    task_id: int
    task_type: TaskType
    priority: CommandPriority
    target_child_id: Optional[int] = None  # None = any available
    input_data: dict[str, Any] = Field(default_factory=dict)
    dependencies: list[int] = Field(
        default_factory=list, description="Dependent task IDs"
    )
    timeout_ms: int = Field(default=3000, description="Task timeout")
    timestamp_ms: int


class ChildTaskResult(BaseModel):
    """Task result from Child to Parent agents."""

    task_id: int
    child_id: int
    task_type: TaskType
    success: bool
    result_data: dict[str, Any] = Field(default_factory=dict)
    error_message: Optional[str] = None
    execution_time_ms: float
    timestamp_ms: int


class ParentStatusReport(BaseModel):
    """Status report from Parent to Principal."""

    parent_id: int
    scenario_type: ScenarioType
    active_children: list[int] = Field(
        default_factory=list, description="Active child agent IDs"
    )
    completed_tasks: int = 0
    failed_tasks: int = 0
    current_load: float = Field(
        ge=0.0, le=1.0, description="Load factor (0=idle, 1=saturated)"
    )
    health_status: str = "healthy"
    timestamp_ms: int


class SystemState(BaseModel):
    """Complete system state from Principal perspective."""

    principal_id: int
    active_scenario: ScenarioType
    active_parents: list[int] = Field(default_factory=list)
    active_children: list[int] = Field(default_factory=list)
    total_tasks_completed: int = 0
    total_tasks_failed: int = 0
    system_health: str = "healthy"
    ego_state: Optional[VehicleState] = None
    neighbors: list[NeighborTrack] = Field(default_factory=list)
    timestamp_ms: int


class AgentCapability(BaseModel):
    """Agent capability declaration."""

    agent_id: int
    agent_level: AgentLevel
    supported_scenarios: list[ScenarioType] = Field(default_factory=list)
    supported_tasks: list[TaskType] = Field(default_factory=list)
    max_concurrent_tasks: int = Field(default=5)
    has_mcp_tools: bool = False
    mcp_servers: list[str] = Field(default_factory=list)


class CoordinationRequest(BaseModel):
    """Request for multi-agent coordination."""

    request_id: int
    requesting_agent_id: int
    requesting_level: AgentLevel
    coordination_type: str  # "merge", "yield", "overtake", etc.
    involved_agents: list[int] = Field(default_factory=list)
    parameters: dict[str, Any] = Field(default_factory=dict)
    timestamp_ms: int


class CoordinationResponse(BaseModel):
    """Response to coordination request."""

    request_id: int
    responding_agent_id: int
    responding_level: AgentLevel
    accepted: bool
    reason: Optional[str] = None
    proposed_actions: dict[str, Any] = Field(default_factory=dict)
    timestamp_ms: int
