"""ICARE Principal Agent Tools"""

from .health_monitor import (
    check_system_health,
    get_agent_status,
    get_scenario_status,
)
from .coordination import (
    switch_scenario,
    coordinate_parents,
    get_active_agents,
)
from .dashboard import (
    generate_health_dashboard,
    get_system_metrics,
    get_communication_flow,
)

__all__ = [
    "check_system_health",
    "get_agent_status",
    "get_scenario_status",
    "switch_scenario",
    "coordinate_parents",
    "get_active_agents",
    "generate_health_dashboard",
    "get_system_metrics",
    "get_communication_flow",
]
