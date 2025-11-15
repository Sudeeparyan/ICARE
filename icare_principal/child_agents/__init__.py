"""
Child agents for task execution in the ICARE hierarchical system.

Child agents execute specific tasks (tracking, planning, control, perception, safety)
and communicate with their parent agents via the A2A bus.

Architecture:
    Parent Agent (Scenario Coordinator)
    ├── Tracking Child (Vehicle State Estimation)
    ├── Planning Child (Trajectory Planning)
    ├── Control Child (Low-Level Control)
    ├── Perception Child (Sensor Fusion)
    └── Safety Child (Collision Avoidance)
"""

from .tracking_child import TrackingChildAgent
from .planning_child import PlanningChildAgent
from .control_child import ControlChildAgent
from .perception_child import PerceptionChildAgent
from .safety_child import SafetyChildAgent

__all__ = [
    "TrackingChildAgent",
    "PlanningChildAgent",
    "ControlChildAgent",
    "PerceptionChildAgent",
    "SafetyChildAgent",
]
