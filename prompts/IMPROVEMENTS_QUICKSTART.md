# Using the Improved ICARE System

## Quick Start with Improvements

The ICARE system has been enhanced with production-ready patterns from ADK reference implementations. Here's how to use the new features.

## What's New

### 🎯 Key Improvements

1. **Automatic Performance Monitoring** - All agents track execution time
2. **Circuit Breakers** - Prevents cascading failures
3. **Retry Logic** - Handles transient errors automatically
4. **Graceful Shutdown** - Proper cleanup on exit
5. **Enhanced Logging** - Better debugging and monitoring
6. **Comprehensive Tests** - Improved test coverage

## Running the System

### Standard Usage (Nothing Changed!)

```bash
# Your existing commands still work exactly the same
python main.py
```

The system will now automatically:
- ✅ Track agent execution times
- ✅ Handle failures gracefully with circuit breakers
- ✅ Retry failed operations
- ✅ Shutdown cleanly on Ctrl+C
- ✅ Log detailed performance metrics

### View the Improvements in Action

Run the system and watch for these new log messages:

```
[BEFORE] decision_agent processing request #1
[AFTER] decision_agent completed request #1 in 0.025s
Circuit breaker 'perception' recorded success
Step 10: ego=(100.5, 3.5), v=25.0 m/s, neighbors=2, action=['1.00', '0.00']
```

## New Features to Try

### 1. Run Enhanced Tests

```bash
# Test all improvements
pytest test_integration_improved.py -v

# Test specific features
pytest test_integration_improved.py::test_circuit_breaker -v
pytest test_integration_improved.py::test_retry_with_backoff -v
```

### 2. Use Utility Functions in Your Code

```python
from icare.utils import retry_with_backoff, CircuitBreaker

# Wrap unreliable operations
async def my_function():
    result = await retry_with_backoff(
        risky_operation,
        max_retries=3,
        initial_delay=1.0
    )
    return result

# Protect critical paths
breaker = CircuitBreaker(
    failure_threshold=5,
    timeout=60.0,
    name="my_breaker"
)

result = await breaker.call(critical_operation)
```

### 3. Monitor Agent Performance

Check the logs for execution time tracking:

```bash
# View the log file
type logs\icare.log | findstr "completed"

# You'll see entries like:
# [AFTER] coordinator_agent completed request #1 in 0.045s
# [AFTER] decision_agent completed request #2 in 0.028s
```

### 4. Test Graceful Shutdown

```bash
# Start the system
python main.py

# Press Ctrl+C - you'll see:
# Received signal 2, initiating graceful shutdown...
# Cleaning up system resources...
# ✓ Stopped coordinator
# ✓ Closed simulator client
# ICARE System Stopped
```

## Understanding the Logs

### New Log Format

```
2025-11-08 10:30:45.123 | INFO | module:function:line | message
```

- **Millisecond precision** for performance analysis
- **File:line numbers** for easy debugging
- **Structured format** for log parsing

### Performance Metrics

Watch for these messages:

```
[BEFORE] agent processing request #N
[AFTER] agent completed request #N in X.XXXs
```

If execution time > 1s:
```
Slow request detected: [AFTER] agent completed request #N in 2.345s
```

### Circuit Breaker Status

```
Circuit breaker 'perception' recorded success
Circuit breaker 'perception' opened after 5 failures
Circuit breaker 'perception' attempting to close
```

## Configuration (No Changes Needed!)

Your existing configuration files work unchanged:
- `icare/configs/base.yaml` - Same as before
- `icare/configs/a2a.yaml` - Same as before
- `.env` - Same as before

## Common Patterns

### Pattern 1: Reliable External Calls

```python
from icare.utils import retry_with_backoff, CircuitBreaker

# Create circuit breaker once
mcp_breaker = CircuitBreaker(
    failure_threshold=3,
    timeout=30.0,
    name="mcp_client"
)

# Use in your code
async def fetch_data():
    # Combine circuit breaker + retry
    result = await mcp_breaker.call(
        retry_with_backoff,
        fetch_from_mcp,
        max_retries=3
    )
    return result
```

### Pattern 2: Agent with Callbacks

```python
from google.adk.agents import Agent
from icare.agents.callbacks import before_agent_callback, after_agent_callback

my_agent = Agent(
    name="custom_agent",
    model="gemini-2.0-flash",
    description="My custom agent",
    before_agent_callback=before_agent_callback,
    after_agent_callback=after_agent_callback,
    instruction="..."
)
```

### Pattern 3: State Management

```python
from icare.utils import add_interaction_to_history, format_state_for_prompt

# Track interactions
add_interaction_to_history(
    session_service,
    app_name="icare",
    user_id="agent_0",
    session_id=session_id,
    interaction={"type": "decision", "action": [1.0, 0.0]}
)

# Format for prompts
formatted = format_state_for_prompt(session.state)
# Use in agent instruction
```

## Troubleshooting

### Issue: "Circuit breaker is open"

**Cause:** Too many failures in a component

**Solution:**
1. Check logs for the underlying errors
2. Fix the root cause
3. Wait for timeout (circuit will auto-close)
4. Or restart the system

### Issue: Slow Performance

**Check the logs:**
```bash
type logs\icare.log | findstr "Slow request"
```

Look for patterns:
- Which agent is slow?
- What operations are taking time?
- Is it consistent or intermittent?

### Issue: "All attempts failed"

**Cause:** Retry logic exhausted

**Solution:**
1. Check the underlying service
2. Increase max_retries if transient
3. Check network connectivity
4. Review service configuration

## Files to Know

### New Files (You Can Use These!)
- `icare/agents/callbacks.py` - Monitoring callbacks
- `icare/utils.py` - Utility functions
- `test_integration_improved.py` - Enhanced tests
- `IMPLEMENTATION_IMPROVEMENTS.md` - Detailed guide
- `IMPLEMENTATION_IMPROVEMENTS_SUMMARY.md` - Summary

### Modified Files (Still Work the Same!)
- `main.py` - Enhanced but compatible
- All agent files - Added callbacks

### Unchanged Files (No Migration Needed!)
- Configuration files in `icare/configs/`
- Schema definitions in `icare/libs/schemas.py`
- MCP clients
- A2A messaging

## Migration Checklist

If you have custom code, check these:

### ✅ Your existing code still works
- No changes required to run
- All APIs unchanged
- Configuration compatible

### 🎯 To adopt new features:
- [ ] Add callbacks to custom agents (optional)
- [ ] Use retry logic for unreliable ops (recommended)
- [ ] Add circuit breakers for critical paths (recommended)
- [ ] Use enhanced logging format (automatic)
- [ ] Adopt graceful shutdown pattern (automatic)

## Examples

### Before (Still Works!)

```python
# Your existing code
async def main():
    agents = create_agents()
    for step in range(100):
        state = await perception.fetch()
        proposal = await decision.decide(state)
        action = await safety.validate(proposal)
        await asyncio.sleep(0.1)
```

### After (Enhanced!)

```python
# New pattern with improvements
async def main():
    # Initialize with retry
    agents = await retry_with_backoff(create_agents)
    
    # Circuit breaker for perception
    breaker = CircuitBreaker(failure_threshold=5)
    
    try:
        for step in range(100):
            # Protected fetch
            state = await breaker.call(perception.fetch)
            
            # Rest is the same
            proposal = await decision.decide(state)
            action = await safety.validate(proposal)
            
            await asyncio.sleep(0.1)
    finally:
        # Automatic cleanup
        await cleanup(agents)
```

## Getting Help

1. **Check the logs:** `logs/icare.log` has detailed traces
2. **Review documentation:** `IMPLEMENTATION_IMPROVEMENTS.md`
3. **Run tests:** `pytest test_integration_improved.py -v`
4. **Check examples:** Look at `main.py` for patterns

## Summary

✅ **No breaking changes** - Your code still works
✅ **Automatic improvements** - Just run as before
✅ **Optional features** - Use what you need
✅ **Better reliability** - Handles failures gracefully
✅ **Enhanced monitoring** - See what's happening
✅ **Production ready** - Tested and documented

---

**Start using the improvements today - no changes required!**

Just run `python main.py` and enjoy the enhanced reliability and monitoring.
