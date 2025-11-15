# 🚗 ICARE Hierarchical Multi-Agent System - ADK Web Interface

## ✨ What This Provides

A **complete hierarchical multi-agent system** for ICARE autonomous driving that is **fully visible and interactive through Google ADK web interface**.

Instead of seeing just `icare_coordinator`, you now have full visibility into:
- **Principal Agent** (top-level orchestrator)
- **Parent Agents** (Highway, Urban, Emergency scenario coordinators)
- **Child Agents** (specialized task executors)
- **System health and status**
- **Agent communication flow**
- **Scenario switching**

## 🎯 Quick Start

### 1. Start ADK Web Interface

```cmd
cd d:\NCI_collage\Jobs\work\Implementation\ADK
adk web
```

### 2. Open Your Browser

Navigate to: **http://localhost:8000**

### 3. Select Agent

From the dropdown menu, select: **`icare_principal`**

### 4. Start Interacting!

Try these prompts:

```
Show me the system status

Switch to urban driving mode

What agents are currently active?

Handle a lane change on the highway

Show me the agent hierarchy and communication flow
```

## 📊 System Architecture

```
┌─────────────────────────────────────────┐
│      🎖️ Principal Agent (YOU)           │
│   Global Orchestrator & Health Monitor  │
│   Visible in ADK Web Interface          │
└───────────────┬─────────────────────────┘
                │
        ┌───────┴────────┬────────────┐
        ▼                ▼            ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   Highway    │  │    Urban     │  │  Emergency   │
│   Parent     │  │   Parent     │  │   Parent     │
│  (Freeway)   │  │   (City)     │  │  (Critical)  │
└──────┬───────┘  └──────┬───────┘  └──────┬───────┘
       │                 │                 │
   ┌───┴───┬───┐    ┌───┴───┬───┐    ┌───┴───┐
   ▼       ▼   ▼    ▼       ▼   ▼    ▼       ▼
 Track  Plan Ctrl  Perc  Plan Safe  Safe   Ctrl
 Child  Child Child Child Child Child Child Child
```

### Three-Tier Hierarchy

**Level 1 - Principal Agent:**
- You interact with this in ADK web
- Global orchestrator and system monitor
- Switches scenarios and coordinates parents
- Provides complete visibility

**Level 2 - Parent Agents:**
- **Highway Parent**: Manages freeway driving (lane changes, merging, cruise control)
- **Urban Parent**: Manages city driving (intersections, pedestrians, traffic lights)
- **Emergency Parent**: Handles critical situations (collision avoidance, emergency braking)

**Level 3 - Child Agents:**
- **Tracking Child**: Vehicle state estimation
- **Planning Child**: Trajectory/path planning
- **Control Child**: Low-level vehicle control
- **Perception Child**: Object detection and sensor fusion
- **Safety Child**: Collision avoidance and safety validation

## 🛠️ Available Tools

The Principal Agent has these tools available (you can see them used in chat):

### Health Monitoring
- `check_system_health()` - Overall system status
- `get_agent_status(agent_name)` - Status of specific agent
- `get_scenario_status()` - Current scenario and available scenarios

### Coordination
- `switch_scenario(scenario_name)` - Switch between highway/urban/emergency
- `coordinate_parents(task)` - Coordinate multiple parent agents
- `get_active_agents()` - List all currently active agents

### Visualization
- `generate_health_dashboard()` - ASCII dashboard showing all agents
- `get_system_metrics()` - Quantitative system metrics
- `get_communication_flow()` - Agent communication diagram

## 💬 Example Interactions

### 1. Check System Health

**You:** Show me the system status

**Principal Agent:** 
```
[Calls: generate_health_dashboard()]

╔══════════════════════════════════════════════════╗
║   ICARE HIERARCHICAL MULTI-AGENT SYSTEM          ║
╚══════════════════════════════════════════════════╝

Current Scenario: HIGHWAY
Active Parent: highway_parent

🎖️ PRINCIPAL AGENT (Top Level)
   Status: ✅ ACTIVE

🏢 PARENT AGENTS:
   ✅ HIGHWAY_PARENT (active)
   ⏸️ URBAN_PARENT (standby)
   ⏸️ EMERGENCY_PARENT (standby)

🔧 CHILD AGENTS:
   ✅ tracking_child (active)
   ✅ planning_child (active)
   ✅ control_child (active)
   ⏸️ perception_child (standby)
   ⏸️ safety_child (standby)
```

### 2. Switch Scenarios

**You:** Switch to urban driving mode

**Principal Agent:**
```
[Calls: switch_scenario("urban")]

✅ Switched from highway to urban scenario!

Deactivated: highway_parent
Activated: urban_parent

Active children:
  • perception_child (object detection)
  • planning_child (path planning)
  • safety_child (collision avoidance)

The system is now configured for complex city driving
with pedestrian detection and traffic light recognition.
```

### 3. Handle Tasks

**You:** Handle a lane change on the highway

**Principal Agent:**
```
[Checks: Current scenario is highway ✓]
[Delegates to: highway_parent]

Highway Parent Agent is handling your lane change:

1. Tracking Child: Monitoring neighboring vehicles
2. Planning Child: Computing safe trajectory
3. Control Child: Executing smooth maneuver

The lane change will be performed safely with
proper spacing and smooth acceleration profile.
```

### 4. Emergency Response

**You:** Emergency! Pedestrian jumped into road!

**Principal Agent:**
```
[Calls: coordinate_parents("emergency pedestrian")]
[Calls: switch_scenario("emergency")]

🚨 EMERGENCY RESPONSE ACTIVATED!

Switched to emergency_parent immediately.

Active emergency procedures:
  • Safety Child: Emergency braking engaged
  • Control Child: Evasive maneuver computed
  
Response time: <200ms
All safety constraints enforced.

The vehicle will execute emergency stop
while maintaining stability.
```

### 5. View Agent Communication

**You:** Show me how agents communicate

**Principal Agent:**
```
[Calls: get_communication_flow()]

Communication Flow (HIGHWAY Scenario):
════════════════════════════════════

┌─────────────────┐
│ Principal Agent │ ◀──── Monitors all
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Highway Parent │ ◀──── Coordinates
└────────┬────────┘
         │
    ┌────┴────┬────────┐
    ▼         ▼        ▼
┌──────┐  ┌──────┐  ┌──────┐
│Track │  │ Plan │  │Ctrl  │
└──────┘  └──────┘  └──────┘

Message Types:
• PrincipalCommand: Principal → Parent
• ParentTaskAssignment: Parent → Children
• ChildTaskResult: Children → Parent
• ParentStatusReport: Parent → Principal
```

## 🎯 Scenarios Explained

### Highway Scenario
**When to use:** Freeway, interstate, high-speed driving

**Active Children:**
- Tracking Child: Monitor surrounding vehicles
- Planning Child: Optimize highway trajectories
- Control Child: Smooth acceleration/braking

**Capabilities:**
- Lane changes
- Highway merging
- Adaptive cruise control
- High-speed obstacle avoidance

### Urban Scenario
**When to use:** City streets, complex intersections

**Active Children:**
- Perception Child: Detect pedestrians, cyclists, lights
- Planning Child: Navigate complex environments
- Safety Child: Enforce safety constraints

**Capabilities:**
- Intersection navigation
- Pedestrian detection and yielding
- Traffic light compliance
- Low-speed maneuvering

### Emergency Scenario
**When to use:** Critical safety situations

**Active Children:**
- Safety Child: Emergency procedures
- Control Child: Evasive maneuvers

**Capabilities:**
- Collision avoidance
- Emergency braking
- Evasive steering
- System failure recovery

## 🔌 Integration with Existing ICARE

The hierarchical system **complements** your existing flat architecture:

**Existing (Flat):**
```python
from icare.agents.coordinator import CoordinatorAgent
from icare.agents.perception import PerceptionAgent
from icare.agents.decision import DecisionAgent
from icare.agents.safety import SafetyAgent
```

**New (Hierarchical via ADK Web):**
```python
from icare_principal import root_agent  # Access through ADK web
```

Both can coexist! Use:
- **Flat architecture** for programmatic control (main.py)
- **Hierarchical architecture** for visibility and interactive control (ADK web)

## 📋 Benefits of This Approach

| Feature | Before | Now |
|---------|--------|-----|
| **Visibility** | Only saw coordinator | See entire hierarchy |
| **Interaction** | Programmatic only | Interactive web chat |
| **Scenario Management** | Manual switching | Natural language switching |
| **Health Monitoring** | Check logs | Live dashboard in browser |
| **Agent Coordination** | Code-level | Conversational |
| **Debugging** | Read code/logs | Ask agent questions |

## 🚀 Advanced Usage

### Custom Prompts

```
"What is the current system utilization?"
"Show me which agents are active vs standby"
"Explain the difference between highway and urban scenarios"
"What happens during an emergency scenario?"
"Give me metrics on agent performance"
```

### Scenario Testing

```
"Simulate switching from highway to urban"
"Test emergency response time"
"Show me what agents activate for intersection navigation"
```

### System Analysis

```
"Analyze the agent communication flow"
"What's the health status of all parents?"
"Compare resource usage across scenarios"
```

## 🐛 Troubleshooting

### Agent Not Showing in Dropdown

**Issue:** `icare_principal` not appearing in ADK web

**Solution:**
```cmd
# Ensure you're in the correct directory
cd d:\NCI_collage\Jobs\work\Implementation\ADK

# Restart ADK web
adk web
```

### Import Errors

**Issue:** Module not found errors

**Solution:**
```cmd
# Verify icare_principal directory exists
dir icare_principal

# Check __init__.py exists
dir icare_principal\__init__.py

# Restart ADK
adk web
```

### No Response from Agent

**Issue:** Agent not responding to queries

**Solution:**
- Check your GOOGLE_API_KEY is set in .env
- Verify internet connection for Gemini API
- Check browser console for errors

## 📚 Next Steps

1. **Explore the Interface**: Try all the example prompts above
2. **Understand Scenarios**: Switch between highway/urban/emergency
3. **Monitor System**: Use the dashboard tools regularly
4. **Test Edge Cases**: Try emergency scenarios
5. **Integrate Your Code**: Connect to actual ICARE agents

## 💡 Tips

- The Principal Agent is always watching - you can ask it anything about system state
- Use `generate_health_dashboard()` often to see visual status
- Scenario switching is instant - try different scenarios
- The agent will explain what it's doing - watch for tool calls
- You can interrupt and ask questions mid-task

## 📖 Documentation

- **This file**: Quick start and usage
- **icare_principal/agent.py**: Principal Agent implementation
- **icare_principal/parent_agents/**: Parent agent definitions
- **icare_principal/tools/**: Tool implementations
- **HIERARCHICAL_COMPLETE.md**: Complete hierarchical system docs

## 🎉 Summary

You now have a **fully interactive, visible, hierarchical multi-agent system** accessible through ADK web!

Instead of just seeing "icare_coordinator", you can:
- ✅ See the entire agent hierarchy
- ✅ Switch scenarios naturally
- ✅ Monitor system health
- ✅ Coordinate agents conversationally
- ✅ Debug and analyze the system
- ✅ Get visual dashboards

**Start exploring:** `adk web` → Select `icare_principal` → Start chatting!
