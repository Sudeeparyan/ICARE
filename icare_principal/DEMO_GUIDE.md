# ICARE Principal - Step-by-Step Demo Guide

**Complete walkthrough for demonstrating the hierarchical multi-agent system**

---

## 📦 Prerequisites

### 1. Verify Installation
```bash
cd d:\NCI_collage\Jobs\work\Implementation\ADK
```

### 2. Check Python Environment
```bash
python --version  # Should be Python 3.10+
```

### 3. Verify Google API Key
```bash
# Check .env file exists
type .env

# Should contain:
# GOOGLE_API_KEY=your_key_here
```

### 4. Check Package Installation
```bash
pip list | findstr google-adk
pip list | findstr pydantic
pip list | findstr loguru
```

---

## 🚀 Method 1: ADK Web Interface (Recommended)

### Step 1: Start the Server
```bash
cd d:\NCI_collage\Jobs\work\Implementation\ADK
adk web
```

**Expected Output:**
```
Starting ADK web server...
Server running at http://localhost:8000
Press Ctrl+C to stop
```

### Step 2: Open Browser
- Open your web browser
- Navigate to: **http://localhost:8000**
- You should see the ADK web interface

### Step 3: Select Agent
- In the agent dropdown menu, select: **`icare_principal`**
- The chat interface should load

### Step 4: Test Basic Prompt
Type in the chat:
```
Show me the system status
```

**Expected Response:**
- System health dashboard (ASCII)
- List of parent agents
- List of child agents
- Current scenario status

### Step 5: Try Demo Prompts
Use prompts from `QUICK_DEMO_PROMPTS.md`:

**Quick Test (2 minutes):**
1. `Show me the system status`
2. `Show me the agent hierarchy`
3. `Switch to highway driving scenario`

**Full Demo (15 minutes):**
Follow the progressive demo in `QUICK_DEMO_PROMPTS.md`

---

## 🎯 Method 2: Programmatic Demo

### Step 1: Run the Demo Script
```bash
cd d:\NCI_collage\Jobs\work\Implementation\ADK
python demo_icare_principal_full.py
```

### Step 2: Watch the Output
The script will run 3 demos automatically:
1. **Demo 1:** Highway Lane Change (10 seconds)
2. **Demo 2:** Scenario Switching (10 seconds)
3. **Demo 3:** QoS Monitoring (10 seconds)

**Expected Output:**
```
🚗 ICARE PRINCIPAL - FULL INTEGRATION DEMO
================================================================================
DEMO: Highway Lane Change with A2A Communication
================================================================================
✅ Highway Parent Agent started
✅ Child agents started: Tracking (1001), Planning (1002), Control (1003)
📨 Principal: Sending lane change command
✅ Tasks assigned: track=1, plan=2, control=3
✅ All tasks completed successfully
...
🎉 ALL DEMOS COMPLETED SUCCESSFULLY!
```

### Step 3: Review Logs
Logs are saved in: `logs/icare_principal_full_*.log`

---

## 📋 Demo Scenarios

### Scenario A: System Overview (3 minutes)

**Prompts:**
1. `Show me the system status`
2. `What agents are currently active?`
3. `Show me the agent hierarchy`
4. `What driving scenarios can this system handle?`

**What to Look For:**
- Clear system dashboard
- All agents listed (Principal, 3 Parents, 5+ Children)
- Three-tier hierarchy visualization
- Scenario descriptions (Highway, Urban, Emergency)

---

### Scenario B: Highway Operations (5 minutes)

**Prompts:**
1. `Switch to highway driving scenario`
2. `I need to change lanes on the highway. Target lane is 2, speed 110 km/h`
3. `Enable adaptive cruise control at 100 km/h`
4. `Show me system metrics`

**What to Look For:**
- Highway parent activation
- Child agents: Tracking, Planning, Control
- Task delegation and execution
- Success confirmations
- Performance metrics

---

### Scenario C: Urban Operations (5 minutes)

**Prompts:**
1. `Switch to urban driving mode for city traffic`
2. `I'm approaching a signalized intersection with a red light`
3. `There's a pedestrian crossing ahead. Detect and yield`
4. `Navigate through a busy city street`

**What to Look For:**
- Urban parent activation
- Child agents: Perception, Planning, Safety
- Pedestrian detection capability
- Safety prioritization
- Complex navigation handling

---

### Scenario D: Emergency Response (3 minutes)

**Prompts:**
1. `Emergency! Obstacle detected 20 meters ahead! Execute emergency braking!`
2. `Vehicle cutting into my lane! Evasive maneuvers needed!`
3. `Show me the system's response time`

**What to Look For:**
- Emergency parent immediate activation
- Safety and Control children engaged
- Response time < 200ms mentioned
- Emergency procedures explained
- System recovery

---

### Scenario E: System Monitoring (4 minutes)

**Prompts:**
1. `Give me detailed system metrics`
2. `Show me communication flow between agents`
3. `Check the health of all child agents`
4. `Are there any warnings or errors in the system?`

**What to Look For:**
- Task completion rates
- Response times
- Message statistics
- QoS metrics
- Health status
- No critical errors

---

## 🎬 Presentation Flow (15-minute Demo)

### Introduction (2 min)
"This is the ICARE Principal Agent system - a hierarchical multi-agent architecture for autonomous driving."

**Show:**
- System architecture diagram
- Three-tier hierarchy
- Agent roles

### Part 1: System Capabilities (3 min)
```
Show me the system status
Show me the agent hierarchy
What driving scenarios can this system handle?
```

**Explain:**
- Principal orchestrates everything
- Parents manage scenarios
- Children execute tasks

### Part 2: Highway Scenario (4 min)
```
Switch to highway driving scenario
Change lanes to lane 2 at 110 km/h
Show me system metrics
```

**Highlight:**
- Real-time coordination
- Task breakdown
- Multi-agent collaboration

### Part 3: Urban Scenario (3 min)
```
Switch to urban driving mode
Pedestrian crossing ahead, yield safely
```

**Highlight:**
- Scenario switching
- Safety prioritization
- Perception capabilities

### Part 4: Emergency & Wrap-up (3 min)
```
Emergency! Obstacle ahead! Execute emergency braking!
Show me communication flow statistics
```

**Highlight:**
- Rapid response
- System reliability
- Performance metrics

---

## 🔧 Troubleshooting Guide

### Issue 1: ADK Server Won't Start

**Error:** `Module not found: google.adk`

**Solution:**
```bash
pip install google-adk
```

---

### Issue 2: No Response in Browser

**Check:**
1. Server running? Look for "Server running at http://localhost:8000"
2. Correct URL? Should be `http://localhost:8000`
3. Agent selected? Should see `icare_principal` in dropdown

**Solution:**
```bash
# Restart server
Ctrl+C
adk web
```

---

### Issue 3: "Invalid API Key" Error

**Check:**
```bash
type .env
```

**Solution:**
1. Get API key from https://aistudio.google.com/apikey
2. Update `.env` file:
```
GOOGLE_API_KEY=your_actual_key_here
```
3. Restart ADK server

---

### Issue 4: Agent Not Responding

**Symptoms:** Long wait, no response, timeout

**Solutions:**
1. Check internet connection
2. Verify API key is valid
3. Try simpler prompt: `Hello`
4. Check browser console for errors (F12)
5. Restart server

---

### Issue 5: Demo Script Fails

**Error:** Import errors, module not found

**Solution:**
```bash
# Ensure you're in correct directory
cd d:\NCI_collage\Jobs\work\Implementation\ADK

# Check imports
python -c "from icare_principal.libs.a2a import InProcessA2ABus"

# If fails, check Python path
echo %PYTHONPATH%
```

---

## 📊 Success Metrics

### How to Know It's Working:

✅ **ADK Web:**
- Server starts without errors
- Browser loads interface
- Agent dropdown shows `icare_principal`
- Chat responds to prompts
- Responses are contextual and detailed

✅ **Demo Script:**
- All 3 demos complete
- No Python errors
- 30/30 tasks completed
- "ALL DEMOS COMPLETED SUCCESSFULLY!" message
- Log file created

✅ **System Health:**
- All agents listed as "healthy" or "active"
- 0% message loss
- Response times < 50ms
- 100% task success rate

---

## 📚 Additional Resources

### Documentation:
- `README.md` - System overview
- `FULL_INTEGRATION_README.md` - Technical details
- `IMPLEMENTATION_VERIFICATION.md` - Test results
- `ADK_WEB_DEMO_PROMPTS.md` - Full prompt list
- `QUICK_DEMO_PROMPTS.md` - Quick reference

### Code:
- `agent.py` - Principal Agent definition
- `parent_agents/highway_parent_a2a.py` - Parent example
- `child_agents/` - All child implementations
- `demo_icare_principal_full.py` - Demo script

---

## 🎓 Tips for Best Demos

1. **Start Simple:** "Show me the system status"
2. **Build Complexity:** Progress from overview to specific tasks
3. **Show Hierarchy:** Emphasize three-tier architecture
4. **Highlight Coordination:** Point out multi-agent collaboration
5. **Display Metrics:** Show performance and reliability
6. **Test Edge Cases:** Emergency scenarios, failures
7. **Be Interactive:** Ask follow-up questions
8. **Explain Value:** Why hierarchical? Why multi-agent?

---

## 🎉 Demo Checklist

Before presenting:
- [ ] ADK server tested and working
- [ ] Browser access verified
- [ ] Agent loads correctly
- [ ] Test prompt works
- [ ] Demo script runs successfully
- [ ] Backup prompts prepared
- [ ] Troubleshooting steps ready

During demo:
- [ ] Explain architecture first
- [ ] Show system status
- [ ] Demonstrate scenarios
- [ ] Highlight coordination
- [ ] Display metrics
- [ ] Handle questions

After demo:
- [ ] Share documentation
- [ ] Provide access to code
- [ ] Offer to run additional tests
- [ ] Discuss next steps

---

**You're ready to demonstrate the ICARE Principal system!** 🚀

**Quick Start:** `adk web` → Open browser → Select agent → Type: `Show me the system status`
