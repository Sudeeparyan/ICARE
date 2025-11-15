# ICARE Principal - Quick Demo Prompts

**Quick Reference for ADK Web Interface Testing**

Start server: `adk web` → Open http://localhost:8000 → Select `icare_principal`

---

## 🎯 Top 10 Essential Prompts

### 1. System Overview
```
Show me the system status. I want to see all active agents and their health.
```

### 2. View Hierarchy
```
Can you show me the agent hierarchy? I want to understand how the agents are organized.
```

### 3. Highway Lane Change
```
I need to change lanes on the highway. The target lane is lane 2, and I want to maintain 110 km/h.
```

### 4. Switch to Urban
```
I'm now entering the city. Switch to urban driving mode for complex intersections and pedestrians.
```

### 5. Emergency Braking
```
Obstacle detected 20 meters ahead! Execute emergency braking now!
```

### 6. System Metrics
```
Give me detailed system metrics: task completion rates, response times, and agent performance.
```

### 7. Available Scenarios
```
What driving scenarios can this system handle? Tell me about each one.
```

### 8. Coordinate Multiple Agents
```
I need to execute a complex highway overtaking maneuver that requires all child agents working together.
```

### 9. Communication Stats
```
Show me the communication flow between agents. How many messages have been exchanged?
```

### 10. Complete Journey
```
I'm starting a highway journey. Guide me through: entering the highway, cruising, changing lanes twice, and exiting. Show me all agent interactions.
```

---

## 📋 By Category

### System Health (1-3 min)
- `Show me the current system status`
- `What agents are currently active?`
- `Are there any warnings or errors?`

### Scenario Switching (30 sec each)
- `Switch to highway driving scenario`
- `Switch to urban driving mode`
- `Emergency! Activate emergency protocols`

### Highway Operations (1-2 min each)
- `Change lanes to lane 2 at 110 km/h`
- `Enable adaptive cruise control at 100 km/h`
- `Help me merge into highway traffic`

### Urban Operations (1-2 min each)
- `Navigate through a signalized intersection`
- `Pedestrian crossing ahead, yield safely`
- `Navigate busy city street with parked cars`

### Emergency (30 sec each)
- `Emergency braking! Obstacle ahead!`
- `Vehicle cutting in! Evasive maneuvers!`
- `System failure recovery procedure`

### Performance & Metrics (1 min each)
- `Show me system metrics`
- `Communication flow statistics`
- `Performance benchmarks check`

---

## 🚀 Quick Start Sequence

**5-Minute Demo:**

1. `Show me the system status` *(30 sec)*
2. `Show me the agent hierarchy` *(30 sec)*
3. `Switch to highway driving scenario` *(30 sec)*
4. `Change lanes to lane 2 at 110 km/h` *(1 min)*
5. `Switch to urban driving mode` *(30 sec)*
6. `Pedestrian crossing ahead, yield safely` *(1 min)*
7. `Show me system metrics` *(1 min)*

---

## 🎓 Progressive Demo (15 minutes)

### Part 1: System Overview (3 min)
1. System status
2. Agent hierarchy
3. Available scenarios

### Part 2: Highway Demo (5 min)
4. Switch to highway
5. Lane change maneuver
6. Cruise control
7. Check metrics

### Part 3: Urban Demo (4 min)
8. Switch to urban
9. Intersection navigation
10. Pedestrian detection

### Part 4: Emergency & Metrics (3 min)
11. Emergency scenario
12. Communication stats
13. Final health check

---

## 🎬 Copy-Paste Ready Prompts

```
Show me the system status. I want to see all active agents and their health.
```

```
Switch to highway driving scenario. I'm driving on a freeway at 100 km/h.
```

```
I need to change lanes on the highway. The target lane is lane 2, and I want to maintain 110 km/h.
```

```
Switch to urban driving mode for complex intersections and pedestrians.
```

```
Emergency! There's an obstacle in my path. Activate emergency protocols immediately!
```

```
Give me detailed system metrics: task completion rates, response times, and agent performance.
```

```
Show me the communication flow between agents. How many messages have been exchanged?
```

---

## ✅ Expected Responses

Each prompt should trigger:
- ✅ Clear text response explaining actions
- ✅ Agent coordination details (which agents involved)
- ✅ Task breakdown (what each agent does)
- ✅ Status updates (task progress/completion)
- ✅ Metrics/visualizations (when requested)

---

## 🔍 Verification Checklist

After each prompt, verify:
- [ ] Response is clear and contextual
- [ ] Appropriate agents are mentioned
- [ ] Task delegation is explained
- [ ] Status is reported
- [ ] No errors in response

---

## 💡 Pro Tips

1. **Start Simple**: Begin with system status
2. **Be Specific**: Mention speeds, lanes, distances
3. **Ask Follow-ups**: "Why did you choose that agent?"
4. **Request Visuals**: "Show me a dashboard"
5. **Test Transitions**: Switch between scenarios

---

## 🚨 If Something Doesn't Work

1. Check: `adk web` running? ✅
2. Check: Browser at `http://localhost:8000`? ✅
3. Check: `icare_principal` selected? ✅
4. Check: `.env` has `GOOGLE_API_KEY`? ✅
5. Try: Restart ADK server
6. Try: Simpler prompt first

---

**Ready to test? Start with:** `Show me the system status` 🚀
