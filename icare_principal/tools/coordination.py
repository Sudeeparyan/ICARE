"""
Coordination Tools for ICARE Principal Agent

Tools for coordinating parent agents and switching scenarios.
"""

from typing import Dict, List, Any
from .health_monitor import AGENT_REGISTRY, CURRENT_SCENARIO


def switch_scenario(scenario_name: str) -> Dict[str, Any]:
    """
    Switch the current driving scenario and activate appropriate parent agent.

    Args:
        scenario_name: Name of scenario ('highway', 'urban', or 'emergency')

    Returns:
        Dict with switch status and activated agents
    """
    valid_scenarios = ["highway", "urban", "emergency"]

    if scenario_name not in valid_scenarios:
        return {
            "success": False,
            "error": f"Invalid scenario '{scenario_name}'. Must be one of: {valid_scenarios}",
        }

    # Map scenario to parent
    parent_map = {
        "highway": "highway_parent",
        "urban": "urban_parent",
        "emergency": "emergency_parent",
    }

    old_scenario = CURRENT_SCENARIO["type"]
    old_parent = CURRENT_SCENARIO["active_parent"]
    new_parent = parent_map[scenario_name]

    # Deactivate old parent and children
    if old_parent in AGENT_REGISTRY["parents"]:
        AGENT_REGISTRY["parents"][old_parent]["status"] = "standby"
        for child_name in AGENT_REGISTRY["parents"][old_parent]["children"]:
            if child_name in AGENT_REGISTRY["children"]:
                AGENT_REGISTRY["children"][child_name]["status"] = "standby"

    # Activate new parent and children
    AGENT_REGISTRY["parents"][new_parent]["status"] = "active"
    activated_children = []
    for child_name in AGENT_REGISTRY["parents"][new_parent]["children"]:
        if child_name in AGENT_REGISTRY["children"]:
            AGENT_REGISTRY["children"][child_name]["status"] = "active"
            activated_children.append(child_name)

    # Update current scenario
    CURRENT_SCENARIO["type"] = scenario_name
    CURRENT_SCENARIO["active_parent"] = new_parent

    return {
        "success": True,
        "old_scenario": old_scenario,
        "new_scenario": scenario_name,
        "deactivated_parent": old_parent,
        "activated_parent": new_parent,
        "activated_children": activated_children,
        "message": f"Switched from {old_scenario} to {scenario_name} scenario. "
        f"Activated {new_parent} with {len(activated_children)} children.",
    }


def coordinate_parents(task: str) -> Dict[str, Any]:
    """
    Coordinate multiple parent agents for complex tasks.

    Args:
        task: Description of task requiring coordination

    Returns:
        Dict with coordination plan
    """
    current_parent = CURRENT_SCENARIO["active_parent"]
    scenario_type = CURRENT_SCENARIO["type"]

    # Analyze if task requires scenario switch or multi-parent coordination
    task_lower = task.lower()

    # Emergency keywords trigger emergency parent
    emergency_keywords = ["collision", "crash", "emergency", "brake", "avoid", "danger"]
    if any(keyword in task_lower for keyword in emergency_keywords):
        return {
            "coordination_type": "emergency_escalation",
            "current_parent": current_parent,
            "recommended_action": "switch_scenario('emergency')",
            "reasoning": "Task involves emergency situation requiring immediate safety response",
            "emergency_parent_capabilities": [
                "Emergency braking",
                "Evasive maneuvers",
                "Collision avoidance",
            ],
        }

    # Urban keywords
    urban_keywords = ["intersection", "pedestrian", "traffic light", "city", "urban"]
    if (
        any(keyword in task_lower for keyword in urban_keywords)
        and scenario_type != "urban"
    ):
        return {
            "coordination_type": "scenario_switch",
            "current_parent": current_parent,
            "recommended_action": "switch_scenario('urban')",
            "reasoning": "Task requires urban navigation capabilities",
            "urban_parent_capabilities": [
                "Pedestrian detection",
                "Traffic light recognition",
                "Complex path planning",
            ],
        }

    # Highway keywords
    highway_keywords = ["highway", "freeway", "lane change", "merge", "cruise"]
    if (
        any(keyword in task_lower for keyword in highway_keywords)
        and scenario_type != "highway"
    ):
        return {
            "coordination_type": "scenario_switch",
            "current_parent": current_parent,
            "recommended_action": "switch_scenario('highway')",
            "reasoning": "Task requires highway driving capabilities",
            "highway_parent_capabilities": [
                "Vehicle tracking",
                "Lane management",
                "Adaptive cruise control",
            ],
        }

    # Task suitable for current parent
    return {
        "coordination_type": "current_parent_sufficient",
        "current_parent": current_parent,
        "scenario": scenario_type,
        "message": f"Current {scenario_type} scenario is appropriate for this task",
        "available_children": AGENT_REGISTRY["parents"][current_parent]["children"],
    }


def get_active_agents() -> Dict[str, List[str]]:
    """
    Get list of currently active agents.

    Returns:
        Dict with lists of active agents by type
    """
    active_parents = [
        name
        for name, info in AGENT_REGISTRY["parents"].items()
        if info["status"] == "active"
    ]

    active_children = [
        name
        for name, info in AGENT_REGISTRY["children"].items()
        if info["status"] == "active"
    ]

    integrated_flat = list(AGENT_REGISTRY["flat_agents"].keys())

    return {
        "parents": active_parents,
        "children": active_children,
        "flat_agents": integrated_flat,
        "total_active": len(active_parents)
        + len(active_children)
        + len(integrated_flat),
        "current_scenario": CURRENT_SCENARIO["type"],
    }
