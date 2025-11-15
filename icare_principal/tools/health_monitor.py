"""
Health Monitoring Tools for ICARE Principal Agent

Monitors the health and status of all agents in the hierarchical system.
"""

from typing import Dict, List, Any
from datetime import datetime


# Simulated agent registry (in production, this would query actual agents)
AGENT_REGISTRY = {
    "parents": {
        "highway_parent": {
            "status": "active",
            "scenario": "highway",
            "children": ["tracking_child", "planning_child", "control_child"],
            "last_heartbeat": None,
        },
        "urban_parent": {
            "status": "standby",
            "scenario": "urban",
            "children": ["perception_child", "planning_child", "safety_child"],
            "last_heartbeat": None,
        },
        "emergency_parent": {
            "status": "standby",
            "scenario": "emergency",
            "children": ["safety_child", "control_child"],
            "last_heartbeat": None,
        },
    },
    "children": {
        "tracking_child": {
            "status": "active",
            "parent": "highway_parent",
            "task": "vehicle_tracking",
        },
        "planning_child": {
            "status": "active",
            "parent": "highway_parent",
            "task": "trajectory_planning",
        },
        "control_child": {
            "status": "active",
            "parent": "highway_parent",
            "task": "vehicle_control",
        },
        "perception_child": {
            "status": "standby",
            "parent": "urban_parent",
            "task": "object_detection",
        },
        "safety_child": {
            "status": "standby",
            "parent": "urban_parent",
            "task": "collision_avoidance",
        },
    },
    "flat_agents": {
        "coordinator": {"status": "integrated", "type": "CoordinatorAgent"},
        "perception": {"status": "integrated", "type": "PerceptionAgent"},
        "decision": {"status": "integrated", "type": "DecisionAgent"},
        "safety": {"status": "integrated", "type": "SafetyAgent"},
    },
}

CURRENT_SCENARIO = {"type": "highway", "active_parent": "highway_parent"}


def check_system_health() -> Dict[str, Any]:
    """
    Check overall system health including all agents.

    Returns:
        Dict with system health status, active agents, and any issues
    """
    now = datetime.now().isoformat()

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

    standby_agents = len(
        [p for p in AGENT_REGISTRY["parents"].values() if p["status"] == "standby"]
    ) + len(
        [c for c in AGENT_REGISTRY["children"].values() if c["status"] == "standby"]
    )

    return {
        "status": "healthy",
        "timestamp": now,
        "current_scenario": CURRENT_SCENARIO["type"],
        "active_parent": CURRENT_SCENARIO["active_parent"],
        "agents": {
            "parents": {
                "total": len(AGENT_REGISTRY["parents"]),
                "active": len(active_parents),
                "active_list": active_parents,
            },
            "children": {
                "total": len(AGENT_REGISTRY["children"]),
                "active": len(active_children),
                "active_list": active_children,
            },
            "flat_agents": {
                "total": len(AGENT_REGISTRY["flat_agents"]),
                "integrated": len(
                    [
                        a
                        for a in AGENT_REGISTRY["flat_agents"].values()
                        if a["status"] == "integrated"
                    ]
                ),
            },
            "standby": standby_agents,
        },
        "issues": [],
        "summary": f"System healthy. Running {CURRENT_SCENARIO['type']} scenario with {len(active_children)} active children.",
    }


def get_agent_status(agent_name: str) -> Dict[str, Any]:
    """
    Get detailed status of a specific agent.

    Args:
        agent_name: Name of the agent to check

    Returns:
        Dict with agent status details
    """
    # Check parents
    if agent_name in AGENT_REGISTRY["parents"]:
        agent = AGENT_REGISTRY["parents"][agent_name]
        return {
            "agent_name": agent_name,
            "type": "parent",
            "status": agent["status"],
            "scenario": agent["scenario"],
            "children": agent["children"],
            "last_heartbeat": agent["last_heartbeat"] or "No heartbeat recorded",
        }

    # Check children
    if agent_name in AGENT_REGISTRY["children"]:
        agent = AGENT_REGISTRY["children"][agent_name]
        return {
            "agent_name": agent_name,
            "type": "child",
            "status": agent["status"],
            "parent": agent["parent"],
            "task": agent["task"],
        }

    # Check flat agents
    if agent_name in AGENT_REGISTRY["flat_agents"]:
        agent = AGENT_REGISTRY["flat_agents"][agent_name]
        return {
            "agent_name": agent_name,
            "type": "flat_agent",
            "status": agent["status"],
            "agent_type": agent["type"],
            "integration": "Part of ICARE core system, wrapped by hierarchical structure",
        }

    return {
        "error": f"Agent '{agent_name}' not found in registry",
        "available_agents": list(AGENT_REGISTRY["parents"].keys())
        + list(AGENT_REGISTRY["children"].keys())
        + list(AGENT_REGISTRY["flat_agents"].keys()),
    }


def get_scenario_status() -> Dict[str, Any]:
    """
    Get status of current scenario and available scenarios.

    Returns:
        Dict with scenario information
    """
    current = CURRENT_SCENARIO["type"]
    active_parent = CURRENT_SCENARIO["active_parent"]

    scenarios = {
        "highway": {
            "description": "High-speed freeway driving",
            "parent": "highway_parent",
            "children": ["tracking_child", "planning_child", "control_child"],
            "use_cases": ["Lane changes", "Adaptive cruise", "Highway merging"],
        },
        "urban": {
            "description": "Complex city environment",
            "parent": "urban_parent",
            "children": ["perception_child", "planning_child", "safety_child"],
            "use_cases": ["Intersections", "Pedestrians", "Traffic lights"],
        },
        "emergency": {
            "description": "Critical safety situations",
            "parent": "emergency_parent",
            "children": ["safety_child", "control_child"],
            "use_cases": [
                "Collision avoidance",
                "Emergency braking",
                "Evasive maneuvers",
            ],
        },
    }

    return {
        "current_scenario": current,
        "active_parent": active_parent,
        "scenarios": scenarios,
        "can_switch": True,
        "switching_instructions": "Use switch_scenario(scenario_name) to change scenarios",
    }
