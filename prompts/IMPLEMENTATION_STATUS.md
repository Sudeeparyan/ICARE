# ICARE Multi-Agent System - Implementation Progress

## Overview
ICARE (Intelligent Cooperative Autonomous Reasoning Engine) is a production-grade multi-agent system built with Google ADK, MCP (Model Context Protocol), and A2A (Agent-to-Agent) messaging.

## Project Structure

```
icare/
├── pyproject.toml              ✅ Complete with all dependencies
├── configs/
│   ├── base.yaml               ✅ System configuration
│   ├── a2a.yaml                ✅ A2A bus configuration
│   └── logging.yaml            ✅ Logging configuration
├── libs/
│   ├── schemas.py              ✅ Core Pydantic data models
│   ├── a2a/
│   │   ├── __init__.py         ✅ Module exports
│   │   ├── intent.proto        ✅ Protobuf schema
│   │   ├── schemas.py          ✅ Intent message schemas
│   │   ├── codecs.py           ✅ QSGD8 quantization & encoding
│   │   ├── signing.py          ✅ Ed25519 signing/verification
│   │   ├── qos.py              ✅ QoS monitoring
│   │   └── bus.py              ✅ In-process pub/sub bus
│   └── mcp_clients/
│       ├── __init__.py         ✅ Module exports
│       ├── filesystem_client.py ✅ File operations MCP client
│       ├── vectorstore_client.py ✅ Vector store MCP client
│       └── sim_client.py       ✅ Simulator MCP client
├── agents/
│   └── coordinator/
│       ├── __init__.py
│       ├── agent.py            ✅ Coordinator agent with ADK
│       ├── runbooks.py         ✅ Deployment runbooks
│       └── policies/
│           ├── __init__.py
│           └── routing.py      ⏳ In progress
├── sims/
│   ├── carla_stub/
│   │   └── mcp_server.py       ✅ CARLA simulator stub
│   └── sumo_stub/
│       └── mcp_server.py       ✅ SUMO simulator stub
```

## Completed Components

### 1. Configuration & Dependencies ✅
- **pyproject.toml**: Complete project setup with Google ADK, pydantic, httpx, fastapi, protobuf, ed25519, numpy, scipy, osqp, loguru, opentelemetry, pytest, hypothesis
- **base.yaml**: System runtime, MCP endpoints, agent configs, safety parameters, fallback thresholds
- **a2a.yaml**: Bus configuration (inproc/nats/redis), security settings, QoS thresholds
- **logging.yaml**: Structured JSON logging with rotation

### 2. Core Data Schemas ✅
**libs/schemas.py** provides:
- `Role` enum (Follower, Leader, MergeRequester, Yield, Emergency)
- `VehicleState`: Position, velocity, acceleration, lane
- `NeighborTrack`: Tracked neighbor vehicles
- `DelayStats`: Network/processing latency metrics
- `AugmentedState`: Complete decision-making state
- `GoalSpec`: High-level coordinator goals
- `ControlProposal`: (mu, sigma) from decision agent
- `CbfDiagnostics`: QP solver diagnostics
- `SafetyReport`: Safety validation results
- `QosMeta`: RTT, loss, jitter metrics
- `Intent`: A2A message dataclass
- `MetricsSnapshot`: System-wide metrics

### 3. A2A Messaging Infrastructure ✅
**libs/a2a/** provides complete A2A implementation:

#### Schemas & Codecs
- **intent.proto**: Protobuf message definition
- **schemas.py**: Intent dataclass with validation
- **codecs.py**: 
  - QSGD-8 quantization (float32 → int8)
  - Binary encoding/decoding (<120 bytes)
  - Intent serialization with compression

#### Signing & Security
- **signing.py**:
  - Ed25519 key generation
  - Message signing/verification
  - Environment-based key loading
  - Deterministic test vectors

#### QoS Monitoring
- **qos.py**:
  - Rolling window metrics (RTT, loss, jitter)
  - Threshold violation detection
  - Event logging

#### Message Bus
- **bus.py**:
  - Async pub/sub with ring buffers
  - Backpressure handling
  - Message deduplication (seq tracking)
  - QoS integration
  - Statistics tracking

### 4. MCP Clients ✅
**libs/mcp_clients/** provides:

#### FilesystemClient
- Async file read/write
- Directory listing
- Retry with exponential backoff
- Circuit breaker pattern
- Token authentication

#### VectorStoreClient
- Embedding storage/retrieval
- Similarity search (top-k)
- Metadata support
- Circuit breaker protection

#### SimClient
- Sim reset/step/snapshot
- MessagePack state encoding
- Vehicle state queries
- Weather control (CARLA)
- Metrics endpoint

### 5. MCP Server Stubs ✅
**sims/** provides simulator stubs:

#### SUMO Stub (sims/sumo_stub/mcp_server.py)
- JSON-RPC 2.0 interface
- Token-based authentication
- Multi-vehicle state simulation
- Simple physics model
- MessagePack snapshots

#### CARLA Stub (sims/carla_stub/mcp_server.py)
- Highway merge scenario
- 4-vehicle initialization
- Lane detection
- Weather presets
- CARLA-style physics

### 6. Coordinator Agent ✅
**agents/coordinator/agent.py** provides:

#### Features
- Google ADK integration
- A2A bus orchestration
- QoS monitoring
- Fallback activation
- Goal publishing
- Health checks
- Metrics tracking
- Runbook execution

#### Runbooks (runbooks.py)
- Step-by-step execution
- Timeout handling
- Retry logic
- Status tracking
- Pre-defined runbooks:
  - `system_startup`: Bootstrap sequence
  - `merge_scenario`: Highway merge setup

## Remaining Components (In Progress)

### Agents to Implement
- [ ] **Perception Agent**: Snapshot fetching, Kalman filtering, state fusion
- [ ] **Decision Agent**: ISDT role classifier, MAPPO sampler, intent publishing
- [ ] **Safety Agent**: CBF QP projection, constraint enforcement

### Safety Implementation
- [ ] **cbf/qp.py**: OSQP-based QP solver
- [ ] **cbf/constraints.py**: Headway, lane, accel/jerk constraints

### Observability
- [ ] FastAPI endpoints (/healthz, /metrics) for each agent
- [ ] OpenTelemetry trace spans
- [ ] Prometheus metrics

### Testing
- [ ] Pytest suite for all components
- [ ] Property tests with Hypothesis
- [ ] Fuzz tests for codecs
- [ ] Coverage >85%

### Documentation
- [ ] README.md: Usage and quickstart
- [ ] ARCHITECTURE.md: System diagrams (Mermaid)
- [ ] SECURITY.md: Threat model
- [ ] API.md: A2A protocol docs

### Scripts & CI
- [ ] dev_bootstrap.sh: Environment setup
- [ ] run_local.sh: Start all services
- [ ] gen_sbom.sh: Generate SBOM
- [ ] gen_keys.py: Generate Ed25519 keys
- [ ] .github/workflows/ci.yml: Lint, test, build

## Key Design Decisions

### 1. Deterministic Execution
- Seed: 42 everywhere
- Quantized latent vectors for reproducibility
- Sequence numbers prevent replay

### 2. Safety First
- All control goes through CBF projection
- Conservative fallback (SLM policy)
- QoS monitoring triggers degraded mode

### 3. Offline Capable
- In-process bus (no external deps by default)
- Stub simulators for development
- Local-first design

### 4. Type Safety
- Pydantic models for all schemas
- Type hints throughout
- Mypy strict mode

### 5. Observability
- Structured JSON logs
- Correlation IDs
- Message sequence tracking
- QoS metrics per agent

## Message Flow

```
Coordinator → Goal → Decision Agent
                         ↓
                    Role+Latent
                         ↓
                     A2A Bus → Neighbors
                         ↓
              Decision → (mu, sigma)
                         ↓
                    Safety (CBF QP)
                         ↓
                      u_safe
                         ↓
                     Simulator
                         ↓
                    Perception → AugmentedState → Decision
```

## A2A Message Format

**Binary Layout** (max 120 bytes):
```
[agent_id:4][role:1][seq:4][ts:8][rtt:2][loss:1][jitter:2]
[latent_q:36][sig:64]
```

**Latent Encoding**: QSGD-8
- Scale factor (4 bytes)
- Quantized values (32 bytes)
- Compression ratio: ~8x

## Next Steps

1. **Complete remaining agents** (Perception, Decision, Safety)
2. **Implement CBF safety shield** with OSQP
3. **Add comprehensive tests** for all modules
4. **Generate complete documentation**
5. **Create deployment scripts**
6. **Set up CI/CD pipeline**

## Installation

```bash
# Windows CMD
cd icare
python -m venv .venv
.venv\Scripts\activate.bat
pip install -e ".[dev]"

# Set environment variables
set A2A_PRIVKEY=<hex_key>
set A2A_PUBKEY=<hex_key>
set MCP_SIM_TOKEN=dev-token
set GOOGLE_API_KEY=<your_key>
```

## Running

```bash
# Start SUMO simulator
python -m icare.sims.sumo_stub.mcp_server

# Start coordinator
python -m icare.agents.coordinator.agent

# Run tests
pytest
```

## Dependencies Status

⚠️ **Note**: Import errors are expected until dependencies are installed:
```bash
pip install -e ".[dev]"
```

Required packages:
- google-genai (ADK)
- pydantic, httpx, fastapi, uvicorn
- protobuf, PyNaCl (ed25519)
- numpy, scipy, osqp
- loguru, opentelemetry
- pytest, hypothesis, mypy, ruff
