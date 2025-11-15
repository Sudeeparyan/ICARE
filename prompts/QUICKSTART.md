# ICARE Quick Start Guide

This guide will get you up and running with the ICARE multi-agent system in minutes.

## Prerequisites

- Python 3.11 or higher
- Windows, Linux, or macOS
- Google API Key (get from https://aistudio.google.com/apikey)

## Step 1: Installation

### Windows
```cmd
# Navigate to project directory
cd d:\NCI_collage\Jobs\work\Implementation\ADK

# Run the installation script
install.bat
```

### Manual Installation
```cmd
# Create virtual environment
python -m venv .venv

# Activate virtual environment (Windows)
.venv\Scripts\activate.bat

# Activate virtual environment (Linux/Mac)
source .venv/bin/activate

# Install ICARE
cd icare
pip install -e ".[dev]"
```

## Step 2: Configuration

### Create Environment File

Copy the example environment file:
```cmd
copy .env.example .env
```

### Edit .env File

Open `.env` and add your configuration:

```env
# Required: Your Google API Key
GOOGLE_API_KEY=AIzaSy...your_actual_key_here

# Generate these in Step 3
A2A_PRIVKEY=
A2A_PUBKEY=

# Default development tokens (OK for testing)
MCP_SIM_TOKEN=dev-token-sim-12345
MCP_FS_TOKEN=dev-token-fs-12345
MCP_VS_TOKEN=dev-token-vs-12345
```

## Step 3: Generate Signing Keys

Generate Ed25519 keys for secure A2A messaging:

```cmd
python -m icare.scripts.gen_keys
```

This will output:
```
A2A_PRIVKEY=abc123...
A2A_PUBKEY=def456...
```

Copy these values into your `.env` file.

## Step 4: Verify Installation

Run the integration tests:

```cmd
pytest test_integration.py -v
```

You should see:
```
test_imports PASSED
test_schema_validation PASSED
test_a2a_bus PASSED
test_qsgd_encoding PASSED
test_signing PASSED
```

## Step 5: Run the System

### Start the Simulator (in one terminal)

```cmd
python -m icare.sims.sumo_stub.mcp_server
```

You should see:
```
INFO: Simulator MCP server starting on port 7010
```

### Start ICARE (in another terminal)

```cmd
python main.py
```

You should see:
```
Starting ICARE Multi-Agent System
Loaded config from icare/configs/base.yaml
Initialized A2A bus
Created all agents
Executing startup runbook...
Startup runbook completed successfully
Starting main control loop...
```

## Step 6: Monitor the System

Watch the console output. You should see messages like:

```
Step 0: ego=(0.0, 0.0), v=15.0, action=[-1.5, 0.0], modified=False
Step 1: ego=(1.5, 0.0), v=14.8, action=[-1.2, 0.0], modified=False
Step 2: ego=(2.9, 0.0), v=14.6, action=[-0.8, 0.0], modified=True
```

This shows:
- **Step**: Simulation step number
- **ego**: Ego vehicle position (x, y)
- **v**: Velocity in m/s
- **action**: Control action [acceleration, steering]
- **modified**: Whether safety agent modified the action

## Congratulations! 🎉

ICARE is now running! The system is:
- ✅ Fetching state from simulator
- ✅ Classifying roles
- ✅ Generating control actions
- ✅ Validating safety
- ✅ Executing in simulation

## Next Steps

### 1. Explore the Code

Key files to review:
- `main.py` - Main orchestration loop
- `icare/agents/coordinator/agent.py` - Coordinator implementation
- `icare/agents/decision/agent.py` - Decision logic
- `icare/agents/safety/cbf/qp.py` - CBF safety shield

### 2. Modify Configuration

Edit `icare/configs/base.yaml` to change:
- Agent models (try `gemini-2.0-flash-exp`)
- Safety parameters (headway, acceleration limits)
- Simulation settings

### 3. Add Custom Scenarios

Create your own runbooks in `icare/agents/coordinator/runbooks.py`:

```python
def create_my_scenario_runbook() -> Runbook:
    return Runbook(
        name="my_scenario",
        description="My custom scenario",
        steps=[
            RunbookStep(
                name="custom_step",
                description="Do something custom",
                action=my_custom_action,
                timeout_s=10.0,
            ),
        ],
    )
```

### 4. Connect Real Simulator

Replace the stub with real CARLA or SUMO:

```python
# In main.py
sim_client = SimClient(
    endpoint="http://localhost:9000",  # Real CARLA/SUMO endpoint
    token=os.getenv("CARLA_TOKEN"),
)
```

### 5. Add Observability

Enable OpenTelemetry in `icare/configs/base.yaml`:

```yaml
runtime:
  otel:
    enabled: true
    endpoint: http://localhost:4317
```

Then view traces in Jaeger or Zipkin.

## Troubleshooting

### Import Errors

**Problem**: `ModuleNotFoundError: No module named 'google'`

**Solution**: Install dependencies:
```cmd
pip install -e ".[dev]"
```

### Google API Key Error

**Problem**: `Error: GOOGLE_API_KEY not set`

**Solution**: Add key to `.env`:
```env
GOOGLE_API_KEY=your_key_here
```

### Simulator Connection Error

**Problem**: `ConnectionError: Cannot connect to simulator`

**Solution**: Start the simulator first:
```cmd
python -m icare.sims.sumo_stub.mcp_server
```

### A2A Signing Error

**Problem**: `SigningError: A2A_PRIVKEY must be set`

**Solution**: Generate keys and add to `.env`:
```cmd
python -m icare.scripts.gen_keys
```

## Common Commands

### Run with Debug Logging
```cmd
set LOG_LEVEL=DEBUG
python main.py
```

### Run Tests with Coverage
```cmd
pytest --cov=icare --cov-report=html
```

### Format Code
```cmd
ruff format .
```

### Type Check
```cmd
mypy icare/
```

### Generate Documentation
```cmd
cd docs
make html
```

## Learning Resources

### Core Documentation
- **[Documentation Index](DOCUMENTATION_INDEX.md)** - Complete documentation guide
- **[Architecture](icare/ARCHITECTURE.md)** - System architecture and design
- **[Security](icare/SECURITY.md)** - Security model and threat analysis
- **[API Reference](icare/API.md)** - A2A protocol and MCP methods
- **[Implementation Status](IMPLEMENTATION_STATUS.md)** - Development progress
- **[Complete Review](IMPLEMENTATION_COMPLETE.md)** - Implementation checklist

### Feature Demonstrations
- **[Demo Prompts](DEMO_PROMPTS.md)** - 60+ prompts showcasing all features
- **[Example Agents](referance_files/)** - ADK reference implementations

### Quick Links by Topic
- **Getting Started:** This file (QUICKSTART.md)
- **Agent Details:** See individual agent files in `icare/agents/*/agent.py`
- **Testing:** `test_integration.py` and `icare/*/tests/`
- **Configuration:** `icare/configs/*.yaml`
- **Troubleshooting:** See sections below and [Documentation Index](DOCUMENTATION_INDEX.md)

## Getting Help

1. Check the documentation files
2. Review the example code in `referance_files/`
3. Look at the integration tests in `test_integration.py`
4. Read the inline code documentation

## What's Next?

Now that you have ICARE running, you can:

1. **Experiment**: Modify scenarios, parameters, and behaviors
2. **Extend**: Add new agents or capabilities
3. **Test**: Write comprehensive tests for your changes
4. **Deploy**: Move from local development to production
5. **Learn**: Study the ADK examples in `referance_files/`

---

**Happy Coding! 🚗🤖**

For more information, see the full documentation in `icare/README.md`.
