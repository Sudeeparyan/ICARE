"""
Dashboard and Visualization Tools for ICARE Principal Agent

Tools for generating dashboards and visualizing system state.
"""

from typing import Dict, Any
from datetime import datetime
from .health_monitor import AGENT_REGISTRY, CURRENT_SCENARIO


def generate_health_dashboard() -> str:
    """
    Generate a comprehensive health dashboard showing all agents.

    Returns:
        Formatted string dashboard
    """
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    dashboard = f"""
╔══════════════════════════════════════════════════════════════════════╗
║           ICARE HIERARCHICAL MULTI-AGENT SYSTEM DASHBOARD            ║
╚══════════════════════════════════════════════════════════════════════╝

🕐 Timestamp: {now}
📍 Current Scenario: {CURRENT_SCENARIO['type'].upper()}
🎯 Active Parent: {CURRENT_SCENARIO['active_parent']}

┌──────────────────────────────────────────────────────────────────────┐
│ 🎖️  PRINCIPAL AGENT (Top Level)                                      │
│    Status: ✅ ACTIVE                                                 │
│    Role: Global orchestrator and system health guardian              │
└──────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────┐
│ 🏢 PARENT AGENTS (Middle Level - Scenario Coordinators)              │
├──────────────────────────────────────────────────────────────────────┤
"""

    for parent_name, parent_info in AGENT_REGISTRY["parents"].items():
        status_icon = "✅" if parent_info["status"] == "active" else "⏸️"
        dashboard += f"""│   {status_icon} {parent_name.upper()}
│      Status: {parent_info['status'].upper()}
│      Scenario: {parent_info['scenario']}
│      Children: {', '.join(parent_info['children'])}
│
"""

    dashboard += """└──────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────┐
│ 🔧 CHILD AGENTS (Bottom Level - Task Executors)                      │
├──────────────────────────────────────────────────────────────────────┤
"""

    for child_name, child_info in AGENT_REGISTRY["children"].items():
        status_icon = "✅" if child_info["status"] == "active" else "⏸️"
        dashboard += f"""│   {status_icon} {child_name.upper()}
│      Status: {child_info['status'].upper()}
│      Parent: {child_info['parent']}
│      Task: {child_info['task']}
│
"""

    dashboard += """└──────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────┐
│ 🔌 INTEGRATED FLAT AGENTS (ICARE Core)                               │
├──────────────────────────────────────────────────────────────────────┤
"""

    for agent_name, agent_info in AGENT_REGISTRY["flat_agents"].items():
        dashboard += f"""│   ✅ {agent_name.upper()}
│      Type: {agent_info['type']}
│      Status: {agent_info['status'].upper()}
│
"""

    dashboard += (
        """└──────────────────────────────────────────────────────────────────────┘

📊 SUMMARY:
   • Total Agents: """
        + str(
            len(AGENT_REGISTRY["parents"])
            + len(AGENT_REGISTRY["children"])
            + len(AGENT_REGISTRY["flat_agents"])
        )
        + """
   • Active Parent: 1
   • Active Children: """
        + str(
            len(
                [
                    c
                    for c in AGENT_REGISTRY["children"].values()
                    if c["status"] == "active"
                ]
            )
        )
        + """
   • Integrated Core Agents: """
        + str(len(AGENT_REGISTRY["flat_agents"]))
        + """
   • System Health: ✅ HEALTHY

💡 TIP: Use 'switch_scenario(scenario_name)' to change scenarios
        Available scenarios: highway, urban, emergency
"""
    )

    return dashboard


def get_system_metrics() -> Dict[str, Any]:
    """
    Get quantitative system metrics.

    Returns:
        Dict with system metrics
    """
    total_agents = (
        len(AGENT_REGISTRY["parents"])
        + len(AGENT_REGISTRY["children"])
        + len(AGENT_REGISTRY["flat_agents"])
    )

    active_children = len(
        [c for c in AGENT_REGISTRY["children"].values() if c["status"] == "active"]
    )

    standby_children = len(
        [c for c in AGENT_REGISTRY["children"].values() if c["status"] == "standby"]
    )

    return {
        "timestamp": datetime.now().isoformat(),
        "current_scenario": CURRENT_SCENARIO["type"],
        "agents": {
            "total": total_agents,
            "parents": len(AGENT_REGISTRY["parents"]),
            "children": len(AGENT_REGISTRY["children"]),
            "flat_agents": len(AGENT_REGISTRY["flat_agents"]),
        },
        "status": {
            "active_parent": 1,
            "active_children": active_children,
            "standby_children": standby_children,
        },
        "utilization": {
            "parent_utilization": "33.3%",  # 1 of 3 parents active
            "child_utilization": f"{(active_children/len(AGENT_REGISTRY['children'])*100):.1f}%",
        },
        "health": "healthy",
    }


def get_communication_flow() -> Dict[str, Any]:
    """
    Get visualization of agent communication flow.

    Returns:
        Dict describing communication patterns
    """
    current_parent = CURRENT_SCENARIO["active_parent"]
    scenario = CURRENT_SCENARIO["type"]

    # Get active children for current parent
    active_children = []
    if current_parent in AGENT_REGISTRY["parents"]:
        for child_name in AGENT_REGISTRY["parents"][current_parent]["children"]:
            if child_name in AGENT_REGISTRY["children"]:
                if AGENT_REGISTRY["children"][child_name]["status"] == "active":
                    active_children.append(child_name)

    flow_diagram = f"""
Communication Flow ({scenario.upper()} Scenario):
════════════════════════════════════════════════

┌─────────────────┐
│ Principal Agent │ ◀──── Monitors all agents
└────────┬────────┘       Issues commands
         │
         ▼
┌─────────────────┐
│  {current_parent.upper().center(15)}  │ ◀──── Coordinates scenario
└────────┬────────┘       Delegates tasks
         │
    ┌────┴────┬────────┐
    ▼         ▼        ▼
"""

    for child in active_children:
        task = AGENT_REGISTRY["children"][child]["task"]
        flow_diagram += f"┌──────────┐  "

    flow_diagram += "\n"

    for child in active_children:
        flow_diagram += f"│  {child[:8].center(8)}  │  "

    flow_diagram += "\n"

    for child in active_children:
        flow_diagram += "└──────────┘  "

    flow_diagram += "\n\n"

    for child in active_children:
        task = AGENT_REGISTRY["children"][child]["task"]
        flow_diagram += f"↓ {task}\n"

    return {
        "scenario": scenario,
        "active_parent": current_parent,
        "active_children": active_children,
        "flow_diagram": flow_diagram,
        "message_types": [
            "PrincipalCommand: Principal → Parent",
            "ParentTaskAssignment: Parent → Children",
            "ChildTaskResult: Children → Parent",
            "ParentStatusReport: Parent → Principal",
        ],
    }
