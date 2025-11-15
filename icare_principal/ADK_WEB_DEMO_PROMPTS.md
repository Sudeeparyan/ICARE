# ICARE Principal - ADK Web Demo Prompts

**Complete End-to-End Capability Demonstrations**

Use these prompts in the ADK web interface (http://localhost:8000) after selecting the `icare_principal` agent to showcase the full hierarchical multi-agent system.

---

## 🚀 Getting Started

### Start the ADK Web Server

```bash
cd d:\NCI_collage\Jobs\work\Implementation\ADK
adk web
```

Then open your browser to: **http://localhost:8000**  
Select agent: **`icare_principal`**

---

## 📋 Demo Prompts by Category

### 1️⃣ **System Overview & Health**

#### Prompt 1.1: System Status Dashboard
```
Show me the current system status. I want to see all active agents and their health.
```

**Expected Response:**
- Complete system health dashboard (ASCII)
- List of all parent agents (Highway, Urban, Emergency)
- List of all child agents with their roles
- Current scenario (if any)
- Overall system health status

---

#### Prompt 1.2: Agent Hierarchy Visualization
```
Can you show me the agent hierarchy? I want to understand how the agents are organized.
```

**Expected Response:**
- Three-tier architecture diagram
- Principal → Parent → Child relationships
- Agent IDs and roles
- Communication flow diagram

---

#### Prompt 1.3: Active Agents List
```
What agents are currently active in the system?
```

**Expected Response:**
- List of running agents
- Their status (active/standby)
- Current task load
- Scenario assignments

---

### 2️⃣ **Scenario Management**

#### Prompt 2.1: View Available Scenarios
```
What driving scenarios can this system handle? Tell me about each one.
```

**Expected Response:**
- Highway scenario (high-speed freeway)
- Urban scenario (city driving)
- Emergency scenario (critical situations)
- Capabilities of each scenario
- Which parent/child agents are involved

---

#### Prompt 2.2: Switch to Highway Scenario
```
Switch to highway driving scenario. I'm driving on a freeway at 100 km/h.
```

**Expected Response:**
- Confirmation of scenario switch
- Highway parent agent activation
- Child agents: tracking, planning, control activated
- System ready for highway operations

---

#### Prompt 2.3: Switch to Urban Scenario
```
I'm now entering the city. Switch to urban driving mode for complex intersections and pedestrians.
```

**Expected Response:**
- Scenario switch from highway to urban
- Urban parent agent activation
- Child agents: perception, planning, safety activated
- System configured for city driving

---

#### Prompt 2.4: Emergency Situation
```
Emergency! There's an obstacle in my path. Activate emergency protocols immediately!
```

**Expected Response:**
- Emergency scenario activation
- Emergency parent agent takes control
- Safety and control children activated
- Emergency procedures initiated

---

### 3️⃣ **Highway Scenario Operations**

#### Prompt 3.1: Lane Change Maneuver
```
I need to change lanes on the highway. The target lane is lane 2, and I want to maintain 110 km/h. Can you coordinate this maneuver?
```

**Expected Response:**
- Highway parent coordinates the maneuver
- Tracking child: monitors surrounding vehicles
- Planning child: generates lane change trajectory
- Control child: executes the maneuver
- Status updates on task completion

---

#### Prompt 3.2: Highway Cruise Control
```
Enable adaptive cruise control on the highway. Target speed is 100 km/h with a 2-second following distance.
```

**Expected Response:**
- Highway parent assigns cruise control task
- Tracking child: monitors lead vehicle
- Planning child: maintains safe distance
- Control child: adjusts speed smoothly
- Task execution confirmation

---

#### Prompt 3.3: Highway Merging
```
I'm approaching an on-ramp merge point. Help me merge safely into highway traffic.
```

**Expected Response:**
- Highway parent coordinates merge
- Tracking child: identifies merge gap
- Planning child: computes merge trajectory
- Control child: executes merge maneuver

---

### 4️⃣ **Urban Scenario Operations**

#### Prompt 4.1: Intersection Navigation
```
I'm approaching a signalized intersection with a red light. Prepare to stop safely and then proceed when green.
```

**Expected Response:**
- Urban parent handles intersection
- Perception child: detects traffic light
- Planning child: plans stopping trajectory
- Safety child: validates safe stopping distance

---

#### Prompt 4.2: Pedestrian Detection
```
There's a pedestrian crossing ahead. Detect and yield appropriately.
```

**Expected Response:**
- Urban parent prioritizes pedestrian safety
- Perception child: detects pedestrian
- Safety child: calculates safe stopping
- Planning child: adjusts trajectory to yield

---

#### Prompt 4.3: Complex Multi-Lane Urban
```
Navigate through a busy city street with multiple lanes, parked cars, and cross-traffic.
```

**Expected Response:**
- Urban parent coordinates complex navigation
- Perception child: tracks all objects
- Planning child: finds safe path
- Safety child: continuous validation

---

### 5️⃣ **Emergency Scenarios**

#### Prompt 5.1: Emergency Braking
```
Obstacle detected 20 meters ahead! Execute emergency braking now!
```

**Expected Response:**
- Emergency parent takes immediate control
- Safety child: validates emergency action
- Control child: maximum deceleration
- System response time < 200ms

---

#### Prompt 5.2: Collision Avoidance
```
Vehicle cutting into my lane! I need evasive maneuvers immediately!
```

**Expected Response:**
- Emergency parent coordinates avoidance
- Safety child: computes safe escape route
- Control child: executes evasive steering
- Quick recovery to safe state

---

#### Prompt 5.3: System Failure Recovery
```
One of the child agents has failed. How does the system recover?
```

**Expected Response:**
- System detects failure
- Parent agent reassigns tasks
- Redundant agents activated
- Graceful degradation explanation

---

### 6️⃣ **Multi-Agent Coordination**

#### Prompt 6.1: Coordinate Multiple Agents
```
I need to execute a complex highway overtaking maneuver that requires all child agents working together. Coordinate this for me.
```

**Expected Response:**
- Highway parent orchestrates all children
- Tracking: monitors target and neighbors
- Planning: generates overtake trajectory
- Control: executes multi-phase maneuver
- Real-time coordination updates

---

#### Prompt 6.2: Task Delegation
```
Show me how tasks are delegated from you to parent agents and then to child agents.
```

**Expected Response:**
- Explanation of hierarchical delegation
- Example task breakdown
- Parent selection logic
- Child assignment strategy

---

#### Prompt 6.3: Parallel Task Execution
```
Execute multiple tasks simultaneously: track all vehicles, plan a route change, and monitor safety constraints.
```

**Expected Response:**
- Multiple tasks assigned in parallel
- Different child agents work concurrently
- Results aggregated at parent level
- Coordination without conflicts

---

### 7️⃣ **System Metrics & Performance**

#### Prompt 7.1: Show System Metrics
```
Give me detailed system metrics: task completion rates, response times, and agent performance.
```

**Expected Response:**
- Quantitative metrics dashboard
- Task success/failure rates
- Average response times
- Agent utilization levels

---

#### Prompt 7.2: Communication Statistics
```
Show me the communication flow between agents. How many messages have been exchanged?
```

**Expected Response:**
- Message count statistics
- Topic-based breakdown
- A2A bus performance
- QoS metrics (latency, loss, jitter)

---

#### Prompt 7.3: Performance Benchmarks
```
What are the performance benchmarks for this system? Are we meeting targets?
```

**Expected Response:**
- Target vs actual performance
- Task latency < 50ms
- Throughput > 1000 msg/s
- Success rate metrics

---

### 8️⃣ **Advanced Capabilities**

#### Prompt 8.1: Agent Status Check
```
What is the detailed status of the highway parent agent?
```

**Expected Response:**
- Specific agent details
- Current load and capacity
- Active children count
- Recent task history

---

#### Prompt 8.2: Scenario Status
```
Tell me about the current scenario and what capabilities are available right now.
```

**Expected Response:**
- Current active scenario
- Available maneuvers
- Active agent roster
- System capabilities in current mode

---

#### Prompt 8.3: Communication Flow Diagram
```
Generate a communication flow diagram showing how messages travel through the system.
```

**Expected Response:**
- Visual/ASCII diagram
- Message paths
- Topic subscriptions
- Delivery statistics

---

### 9️⃣ **Troubleshooting & Monitoring**

#### Prompt 9.1: Check for Issues
```
Are there any warnings, errors, or issues in the system right now?
```

**Expected Response:**
- System health check
- Any warnings or errors
- QoS threshold violations
- Recommended actions

---

#### Prompt 9.2: Agent Health Check
```
Check the health of all child agents. Are they responding properly?
```

**Expected Response:**
- Individual child agent status
- Response times
- Task completion rates
- Any stuck or failed agents

---

#### Prompt 9.3: Debug Task Failure
```
One of my tasks failed. Can you tell me why and what happened?
```

**Expected Response:**
- Task failure analysis
- Error messages and logs
- Which agent failed
- Suggested resolution

---

### 🔟 **Comprehensive End-to-End Demo**

#### Prompt 10.1: Complete Highway Journey
```
I'm starting a highway journey. Guide me through: entering the highway, cruising at speed, changing lanes twice, and then exiting safely. Show me all agent interactions.
```

**Expected Response:**
- Multi-phase scenario execution
- All agents coordinating
- Step-by-step task breakdown
- Real-time status updates
- Success confirmation

---

#### Prompt 10.2: Scenario Transition
```
I'm transitioning from highway to urban driving. Show me how the system adapts: switching scenarios, changing active agents, and adjusting capabilities.
```

**Expected Response:**
- Scenario switch process
- Parent agent handoff
- Child agent reconfiguration
- Seamless transition confirmation

---

#### Prompt 10.3: Full System Capability Tour
```
Give me a complete tour of the system's capabilities. Start from system overview, show each scenario, demonstrate agent coordination, and display performance metrics.
```

**Expected Response:**
- Comprehensive system walkthrough
- All scenarios demonstrated
- Agent hierarchy explained
- Performance metrics shown
- Communication flow visualized
- System health confirmed

---

## 🎯 Expected Behavior Summary

### What the Principal Agent Will Do:

1. **Understand Context**: Interpret your request and determine which scenario/agents are needed
2. **Delegate Tasks**: Route requests to appropriate parent agents
3. **Coordinate**: Manage parent agents and monitor their child agents
4. **Report Status**: Provide clear feedback on system state and task progress
5. **Visualize**: Use dashboard tools to show system health and metrics
6. **Explain**: Describe what's happening at each level of the hierarchy

### Response Format:

The Principal Agent will typically respond with:
- 📊 **Visual Dashboards** (ASCII art showing system state)
- 📈 **Metrics & Statistics** (quantitative performance data)
- 🔄 **Status Updates** (what's happening in real-time)
- 📋 **Task Breakdowns** (how work is delegated)
- ✅ **Confirmations** (task success/failure notifications)

---

## 💡 Tips for Best Results

1. **Be Specific**: Mention target speeds, lanes, scenarios explicitly
2. **Ask Follow-ups**: Request more details about specific agents or tasks
3. **Request Visualizations**: Ask for dashboards, diagrams, and flow charts
4. **Check Status**: Regularly ask for system health and metrics
5. **Try Edge Cases**: Test emergency scenarios, failures, complex coordination

---

## 🔧 Troubleshooting

If the agent doesn't respond as expected:

1. **Check ADK Server**: Ensure `adk web` is running
2. **Verify Agent Selection**: Confirm `icare_principal` is selected in dropdown
3. **Check API Key**: Ensure `GOOGLE_API_KEY` is set in `.env`
4. **Simplify Prompt**: Start with basic prompts like "Show system status"
5. **Review Logs**: Check terminal output for errors

---

## 📚 Related Documentation

- **README.md** - System overview and quick start
- **FULL_INTEGRATION_README.md** - Complete integration details
- **IMPLEMENTATION_VERIFICATION.md** - Test results and verification
- **demo_icare_principal_full.py** - Programmatic demo script

---

## 🎉 Success Criteria

You'll know the system is working correctly when:

✅ Principal agent responds to all prompts  
✅ Scenarios can be switched dynamically  
✅ Tasks are delegated to appropriate agents  
✅ Dashboards display system state accurately  
✅ Metrics show healthy performance  
✅ Communication flow is visible  
✅ All agents coordinate smoothly  

**Have fun exploring the hierarchical multi-agent system!** 🚗💨
