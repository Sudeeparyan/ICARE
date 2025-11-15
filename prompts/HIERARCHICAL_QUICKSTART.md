# Hierarchical Multi-Agent System - Quick Start Guide

## What is it?

A **three-tier agent hierarchy** for autonomous driving that provides:
- **Principal Agent**: Top-level orchestrator with complete system understanding
- **Parent Agents**: Scenario coordinators (Highway, Urban, Emergency)
- **Child Agents**: Task executors with MCP tools (Tracking, Planning, Control, etc.)

All agents communicate via **A2A bus** for distributed coordination.

## Installation

```bash
# Already included in ICARE installation
cd d:\NCI_collage\Jobs\work\Implementation\ADK
```

## Quick Demo (5 minutes)

### 1. Run the Complete Demo

```bash
python demo_hierarchical.py
```

This runs 5 scenarios:
1. Highway lane change
2. Urban intersection navigation
3. Emergency collision avoidance
4. Scenario transitions
5. Multi-child coordination

### 2. What You'll See

```
Principal Agent (ID: 1)
├── Highway Parent (ID: 100)
│   ├── Tracking Child (ID: 1001) - Tracks vehicles
│   ├── Planning Child (ID: 1002) - Plans trajectories
│   └── Control Child (ID: 1003) - Executes control
├── Urban Parent (ID: 200)
│   ├── Perception Child (ID: 1004) - Detects objects
│   └── Safety Child (ID: 1005) - Validates safety
└── Emergency Parent (ID: 300)
    └── Executes emergency responses
```

## Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│                  Principal Agent                    │
│  (Strategic decisions, system orchestration)        │
└──────────────────┬──────────────────────────────────┘
                   │ PrincipalCommand via A2A
         ┌─────────┼─────────┐
         ▼         ▼         ▼
    ┌────────┐ ┌──────┐ ┌──────────┐
    │Highway │ │Urban │ │Emergency │  Parent Agents
    │Parent  │ │Parent│ │Parent    │  (Scenario coordinators)
    └────┬───┘ └───┬──┘ └────┬─────┘
         │         │         │ ParentTaskAssignment
    ┌────┼────┬────┼────┬────┼────┐
    ▼    ▼    ▼    ▼    ▼    ▼    ▼
  Track Plan Ctrl Perc Plan Safe Ctrl  Child Agents
  Child Child Child Child Child Child Child (Task executors)
```

## Simple Example: Highway Lane Change

```python
import asyncio
from icare.libs.a2a import InProcessA2ABus
from icare.agents.hierarchical import (
    PrincipalAgent,
    HighwayParent,
    TrackingChild,
    PlanningChild,
    ControlChild,
)
from icare.agents.hierarchical.schemas import ScenarioType, CommandPriority

async def main():
    # 1. Create shared A2A bus
    bus = InProcessA2ABus()
    
    # 2. Create agents
    principal = PrincipalAgent(agent_id=1, a2a_bus=bus)
    highway_parent = HighwayParent(agent_id=100, a2a_bus=bus)
    tracking_child = TrackingChild(agent_id=1001, a2a_bus=bus)
    planning_child = PlanningChild(agent_id=1002, a2a_bus=bus)
    control_child = ControlChild(agent_id=1003, a2a_bus=bus)
    
    # 3. Start all agents
    await asyncio.gather(
        principal.start(),
        highway_parent.start(),
        tracking_child.start(),
        planning_child.start(),
        control_child.start(),
    )
    
    # 4. Issue command from Principal
    await principal.issue_command(
        scenario_type=ScenarioType.HIGHWAY,
        priority=CommandPriority.HIGH,
        parameters={"target_lane": 2, "target_speed": 100.0},
    )
    
    # 5. Wait for execution
    await asyncio.sleep(3.0)
    
    # 6. Check results
    print(f"Principal: {principal.get_stats()}")
    print(f"Highway Parent: {highway_parent.get_stats()}")
    print(f"Tracking Child: {tracking_child.get_stats()}")
    
    # 7. Stop all agents
    await asyncio.gather(
        principal.stop(),
        highway_parent.stop(),
        tracking_child.stop(),
        planning_child.stop(),
        control_child.stop(),
    )

if __name__ == "__main__":
    asyncio.run(main())
```

## Message Flow Example

### Highway Lane Change

```
Step 1: Principal decides to change lanes
  └─> Principal.issue_command(HIGHWAY, "change to lane 2")
  
Step 2: Highway Parent receives command via A2A
  └─> Highway Parent decomposes into tasks:
      ├─> "Track neighbors" → Tracking Child
      ├─> "Plan trajectory" → Planning Child
      └─> "Execute control" → Control Child
      
Step 3: Children execute tasks
  ├─> Tracking Child tracks nearby vehicles
  ├─> Planning Child plans safe trajectory
  └─> Control Child executes steering/throttle
  
Step 4: Children return results
  └─> Highway Parent aggregates results
  
Step 5: Highway Parent reports to Principal
  └─> Principal updates system state
```

## Key Scenarios

### 1. Highway Driving

```python
await principal.issue_command(
    scenario_type=ScenarioType.HIGHWAY,
    parameters={
        "target_lane": 2,
        "target_speed": 100.0,  # km/h
        "maneuver": "lane_change"
    }
)
```

**Activates**: Highway Parent → Tracking, Planning, Control Children

### 2. Urban Navigation

```python
await principal.issue_command(
    scenario_type=ScenarioType.URBAN,
    parameters={
        "intersection_type": "4-way_stop",
        "target_speed": 30.0,
        "pedestrian_detection": True
    }
)
```

**Activates**: Urban Parent → Perception, Planning, Safety Children

### 3. Emergency Response

```python
await principal.issue_command(
    scenario_type=ScenarioType.EMERGENCY,
    priority=CommandPriority.EMERGENCY,
    parameters={
        "threat": "collision_imminent",
        "time_to_collision_s": 1.5
    }
)
```

**Activates**: Emergency Parent → Safety, Control Children

## Testing

### Run All Tests

```bash
pytest test_hierarchical.py -v
```

### Run Specific Test

```bash
pytest test_hierarchical.py::test_end_to_end_hierarchy -v
```

## Integration with Existing ICARE

### Option 1: Use Hierarchical Agents Only

```python
from icare.agents.hierarchical import PrincipalAgent, HighwayParent

# Use new hierarchical system
principal = PrincipalAgent(agent_id=1)
```

### Option 2: Use Flat Agents Only

```python
from icare.agents.coordinator import CoordinatorAgent
from icare.agents.decision import DecisionAgent

# Use existing flat agents
coordinator = CoordinatorAgent(agent_id=0)
decision = DecisionAgent(agent_id=1)
```

### Option 3: Hybrid Approach

```python
# Use hierarchical for complex scenarios
from icare.agents.hierarchical import PrincipalAgent, HighwayParent

# Use flat agents for simple tasks
from icare.agents.safety import SafetyAgent

principal = PrincipalAgent(agent_id=1)
highway_parent = HighwayParent(agent_id=100)
safety_agent = SafetyAgent(agent_id=3)  # Can work with both
```

## Common Operations

### Check System Health

```python
state = principal.get_system_state()
print(f"Health: {state.system_health}")
print(f"Active Parents: {state.active_parents}")
print(f"Active Children: {state.active_children}")
```

### Monitor Task Execution

```python
stats = highway_parent.get_stats()
print(f"Tasks Assigned: {stats['tasks_assigned']}")
print(f"Tasks Completed: {stats['tasks_completed']}")
print(f"Tasks Failed: {stats['tasks_failed']}")
```

### Switch Scenarios

```python
# Start on highway
await principal.issue_command(scenario_type=ScenarioType.HIGHWAY)
await asyncio.sleep(2.0)

# Switch to urban
await principal.issue_command(scenario_type=ScenarioType.URBAN)
await asyncio.sleep(2.0)

# Emergency override
await principal.issue_command(
    scenario_type=ScenarioType.EMERGENCY,
    priority=CommandPriority.EMERGENCY
)
```

## Customization

### Create Custom Parent Agent

```python
from icare.agents.hierarchical.parent import BaseParentAgent
from icare.agents.hierarchical.schemas import ScenarioType, TaskType

class ParkingParent(BaseParentAgent):
    def __init__(self, agent_id: int = 400, **kwargs):
        super().__init__(agent_id, ScenarioType.PARKING, **kwargs)
    
    async def _execute_scenario(self, command):
        # Assign parking-specific tasks
        await self.assign_task(
            task_type=TaskType.PERCEPTION,
            input_data={"detect": ["parking_spots"]}
        )
        await self.assign_task(
            task_type=TaskType.PLANNING,
            input_data={"maneuver": "parallel_park"}
        )
```

### Create Custom Child Agent

```python
from icare.agents.hierarchical.child import BaseChildAgent
from icare.agents.hierarchical.schemas import TaskType

class CommunicationChild(BaseChildAgent):
    def __init__(self, agent_id: int = 1006, **kwargs):
        super().__init__(agent_id, TaskType.COMMUNICATION, **kwargs)
    
    async def _execute_task(self, assignment):
        # Execute V2V communication task
        message = assignment.input_data.get("message")
        # ... send V2V message ...
        return {"status": "sent", "recipients": 5}
```

## Troubleshooting

### Problem: Agents not communicating

**Solution**: Ensure all agents use the same A2A bus instance:
```python
bus = InProcessA2ABus()
principal = PrincipalAgent(agent_id=1, a2a_bus=bus)
parent = HighwayParent(agent_id=100, a2a_bus=bus)
```

### Problem: Tasks not executing

**Solution**: Verify agents are started:
```python
await principal.start()
await parent.start()
await child.start()
```

### Problem: No log output

**Solution**: Configure loguru:
```python
from loguru import logger
logger.add("logs/hierarchical_{time}.log", level="DEBUG")
```

## Performance

- **Principal decision**: < 100ms
- **Parent coordination**: < 50ms
- **Child execution**: 50-500ms (task dependent)
- **End-to-end**: < 1000ms (typical)
- **Emergency response**: < 200ms

## Next Steps

1. **Read Full Documentation**: `icare/agents/hierarchical/README.md`
2. **Run Demo**: `python demo_hierarchical.py`
3. **Run Tests**: `pytest test_hierarchical.py -v`
4. **Create Custom Agents**: Use base classes
5. **Integrate with MCP**: Add MCP tools to Children
6. **Deploy**: Use with real simulators (CARLA, SUMO)

## Support

- **Documentation**: `icare/agents/hierarchical/README.md`
- **Architecture**: `icare/ARCHITECTURE.md`
- **Examples**: `demo_hierarchical.py`, `test_hierarchical.py`
- **Reference**: `referance_files/7-multi-agent/`, `referance_files/10-sequential-agent/`, `referance_files/11-parallel-agent/`

## Key Advantages

✅ **Scalable**: Easy to add new scenarios and tasks  
✅ **Modular**: Each agent is independent  
✅ **Observable**: Complete visibility via logs  
✅ **Testable**: Each level tested independently  
✅ **Extensible**: Add agents without modifying existing  
✅ **Fault-Tolerant**: Failures isolated to agents  
✅ **Distributed**: Agents communicate via A2A bus  

---

**Ready to start?** Run `python demo_hierarchical.py`! 🚀
