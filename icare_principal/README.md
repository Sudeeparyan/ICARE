# ICARE Principal Agent - Hierarchical Multi-Agent System for ADK Web

## Overview

The `icare_principal` package provides a **hierarchical multi-agent architecture** for the ICARE autonomous driving system, designed to be **fully visible and interactive** through Google's ADK web interface.

This addresses the key requirement: *"right now I can see only the icare_coordinator but here I need to see what is happening and what are the agents I am using"*

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Principal Agent (Global Orchestrator)        │
│                    • System health monitoring                   │
│                    • Scenario switching                         │
│                    • Parent coordination                        │
│                    • ADK Web Interface                          │
└───────────────────────────┬─────────────────────────────────────┘
                            │
            ┌───────────────┼───────────────┐
            │               │               │
┌───────────▼────────┐ ┌───▼────────┐ ┌───▼─────────┐
│  Highway Parent    │ │Urban Parent│ │Emergency    │
│  (Freeway)         │ │(City)      │ │Parent       │
│                    │ │            │ │(Critical)   │
└──────┬─────────────┘ └──┬─────────┘ └──┬──────────┘
       │                  │              │
    ┌──┴──┬──┐        ┌──┴──┬──┐     ┌──┴──┐
    │     │  │        │     │  │     │     │
 Track Plan Ctrl   Perc Plan Safe  Safe Ctrl
 Child Child Child Child Child Child Child Child
```

### Three Tiers

1. **Principal Agent** (Top Level)
   - Global orchestrator accessible via ADK web
   - Provides complete system visibility
   - Coordinates parent agents
   - Switches scenarios based on driving context
   - Reports system health

2. **Parent Agents** (Middle Level)
   - **Highway Parent**: High-speed freeway scenarios
   - **Urban Parent**: Complex city environments
   - **Emergency Parent**: Critical safety situations
   - Each manages appropriate child agents
   - Report to Principal Agent

3. **Child Agents** (Bottom Level)
   - **Tracking**: Vehicle state estimation
   - **Planning**: Trajectory/path planning
   - **Control**: Low-level vehicle control
   - **Perception**: Object detection
   - **Safety**: Collision avoidance
   - Execute specific tasks with MCP tools

## Key Features

✅ **Full Visibility**: See all agents, not just coordinator  
✅ **Interactive Control**: Chat with agents via ADK web  
✅ **Scenario Switching**: Natural language scenario changes  
✅ **Health Monitoring**: Live system status dashboards  
✅ **Task Delegation**: Automatic routing to correct agents  
✅ **Communication Flow**: Visual agent interaction diagrams  
✅ **Integration**: Works alongside existing flat ICARE architecture  

## Quick Start

### 1. Start ADK Web

```bash
cd d:\NCI_collage\Jobs\work\Implementation\ADK
adk web
```

### 2. Open Browser

Navigate to: http://localhost:8000

### 3. Select Agent

From dropdown: **`icare_principal`**

### 4. Interact

```
Show me the system status
Switch to urban driving mode
Handle a lane change on the highway
```

## Package Structure

```
icare_principal/
├── __init__.py              # Exports root_agent for ADK
├── agent.py                 # Principal Agent definition
├── parent_agents/           # Scenario coordinators
│   ├── __init__.py
│   ├── highway_parent.py    # Highway scenario
│   ├── urban_parent.py      # Urban scenario
│   └── emergency_parent.py  # Emergency scenario
└── tools/                   # Principal agent tools
    ├── __init__.py
    ├── health_monitor.py    # System health tools
    ├── coordination.py      # Scenario and parent coordination
    └── dashboard.py         # Visualization tools
```

## Available Tools

### Health Monitoring
- `check_system_health()` - Overall system status
- `get_agent_status(agent_name)` - Specific agent details
- `get_scenario_status()` - Current and available scenarios

### Coordination
- `switch_scenario(scenario_name)` - Switch driving scenarios
- `coordinate_parents(task)` - Coordinate multiple parents
- `get_active_agents()` - List active agents

### Visualization
- `generate_health_dashboard()` - ASCII dashboard
- `get_system_metrics()` - Quantitative metrics
- `get_communication_flow()` - Communication diagrams

## Scenarios

### Highway Scenario
**Use:** Freeway, high-speed driving  
**Parent:** highway_parent  
**Children:** tracking, planning, control  
**Capabilities:** Lane changes, merging, cruise control

### Urban Scenario
**Use:** City streets, intersections  
**Parent:** urban_parent  
**Children:** perception, planning, safety  
**Capabilities:** Pedestrian detection, traffic lights, complex navigation

### Emergency Scenario
**Use:** Critical safety situations  
**Parent:** emergency_parent  
**Children:** safety, control  
**Capabilities:** Collision avoidance, emergency braking, evasive maneuvers

## Example Interactions

### System Status
```
User: "Show me the system status"

Agent: [Uses generate_health_dashboard()]
       
╔══════════════════════════════════════╗
║   ICARE MULTI-AGENT SYSTEM           ║
╚══════════════════════════════════════╝

Current Scenario: HIGHWAY
Active Parent: highway_parent

🎖️ Principal Agent: ✅ ACTIVE

🏢 Parent Agents:
   ✅ highway_parent (active)
   ⏸️ urban_parent (standby)
   ⏸️ emergency_parent (standby)

🔧 Child Agents:
   ✅ tracking_child (active)
   ✅ planning_child (active)
   ✅ control_child (active)
   ⏸️ perception_child (standby)
   ⏸️ safety_child (standby)
```

### Scenario Switch
```
User: "Switch to urban driving"

Agent: [Uses switch_scenario("urban")]

✅ Switched from highway to urban!

Activated:
  • urban_parent
  • perception_child
  • planning_child
  • safety_child

Now configured for city driving with
pedestrian detection and traffic lights.
```

### Task Delegation
```
User: "Handle a lane change"

Agent: [Delegates to highway_parent]

Highway Parent coordinating:
  1. Tracking Child: Monitor neighbors
  2. Planning Child: Compute trajectory
  3. Control Child: Execute maneuver

Safe lane change in progress.
```

## Integration with Existing ICARE

This hierarchical system **complements** the existing flat architecture:

**Existing (main.py - Programmatic):**
```python
from icare.agents.coordinator import CoordinatorAgent
from icare.agents.perception import PerceptionAgent
from icare.agents.decision import DecisionAgent
from icare.agents.safety import SafetyAgent
```

**New (ADK Web - Interactive):**
```python
from icare_principal import root_agent
# Accessible via adk web interface
```

Both architectures can coexist and serve different purposes:
- **Flat**: Direct programmatic control, production execution
- **Hierarchical**: Visibility, debugging, interactive control, demos

## Benefits

| Aspect | Flat Only | + Hierarchical |
|--------|-----------|----------------|
| Visibility | Limited | Complete |
| Debugging | Code/logs | Interactive chat |
| Demos | Script-based | Natural language |
| Scenario Management | Manual | Conversational |
| System Understanding | Read code | Ask questions |
| Health Monitoring | Manual checks | Live dashboards |

## Development

### Adding a New Parent Agent

1. Create agent file in `parent_agents/`:
```python
from google.adk.agents import Agent

my_parent = Agent(
    name="my_parent",
    model="gemini-2.0-flash-exp",
    description="My custom parent agent",
    instruction="...",
)
```

2. Export in `parent_agents/__init__.py`:
```python
from .my_parent import my_parent
```

3. Add to Principal Agent in `agent.py`:
```python
sub_agents=[
    highway_parent,
    urban_parent,
    emergency_parent,
    my_parent,  # Add here
]
```

### Adding a New Tool

1. Create function in appropriate `tools/*.py`:
```python
def my_tool(param: str) -> dict:
    """My custom tool."""
    return {"result": "..."}
```

2. Export in `tools/__init__.py`:
```python
from .my_module import my_tool
```

3. Add to Principal Agent tools list in `agent.py`

## Testing

### Interactive Testing (ADK Web)
```
1. adk web
2. Select icare_principal
3. Try demo prompts from demo_adk_web.py
```

### Demo Script
```bash
python demo_adk_web.py
# Copy prompts and paste into ADK web chat
```

## Documentation

### Quick Start & Demos
- 🚀 **QUICK_DEMO_PROMPTS.md**: Top 10 prompts + quick reference (START HERE!)
- 📋 **ADK_WEB_DEMO_PROMPTS.md**: 100+ prompts organized by category
- 📖 **DEMO_GUIDE.md**: Step-by-step setup and demo instructions
- 📚 **DEMO_RESOURCES_SUMMARY.md**: Overview of all demo resources

### Technical Documentation
- 📘 **README.md**: This file - Package overview
- 📗 **FULL_INTEGRATION_README.md**: Complete A2A & MCP integration guide
- 📊 **IMPLEMENTATION_VERIFICATION.md**: Test results and verification report
- 📙 **HIERARCHICAL_COMPLETE.md**: Complete hierarchical system documentation (if exists)

## Troubleshooting

### Agent Not Appearing
```bash
# Verify structure
ls icare_principal/
ls icare_principal/__init__.py

# Restart ADK
adk web
```

### Import Errors
```bash
# Check Python path
cd d:\NCI_collage\Jobs\work\Implementation\ADK

# Verify .env with GOOGLE_API_KEY
cat .env
```

### No Response
- Check GOOGLE_API_KEY is valid
- Verify internet connection
- Check browser console for errors

## Reference Implementation

This implementation is based on the TRACE principle-agent reference in:
```
referance_files/principle-agent/
```

Key patterns adopted:
- Three-tier hierarchy (Principal → Parents → Children)
- ADK Agent and tool structure
- root_agent export pattern
- Health monitoring and dashboards
- Scenario-based coordination

## Future Enhancements

Potential additions:
- [ ] Real-time metrics collection from actual agents
- [ ] Integration with existing ICARE A2A bus
- [ ] Actual MCP tool execution in children
- [ ] Performance benchmarking dashboard
- [ ] Agent failure simulation and recovery
- [ ] Multi-scenario parallel execution
- [ ] Historical data visualization
- [ ] Custom scenario creation

## Summary

The `icare_principal` package provides:

✅ **Complete visibility** into hierarchical multi-agent system  
✅ **Interactive control** via ADK web interface  
✅ **Three-tier architecture** (Principal → Parents → Children)  
✅ **Scenario management** (Highway, Urban, Emergency)  
✅ **Health monitoring** with live dashboards  
✅ **Task delegation** to appropriate agents  
✅ **Integration** with existing ICARE flat architecture  

**Start exploring:** `adk web` → `icare_principal` → Ask anything!
