# ICARE ADK Implementation - Quick Navigation

**ICARE** (Intelligent Cooperative Autonomous Reasoning Engine) - A production-grade multi-agent system for cooperative autonomous driving built with Google ADK.

---

## 🚀 Getting Started (Choose Your Path)

### 📘 I'm New Here (15 minutes)
**Goal:** Get ICARE running and see it in action

1. Read: [QUICKSTART.md](QUICKSTART.md) - Installation and first run
2. Try: [DEMO_PROMPTS.md](DEMO_PROMPTS.md) (Prompts 1-3) - Basic demonstrations
3. Next: Pick a path below based on your role

### 👨‍💻 I'm a Developer (2 hours)
**Goal:** Understand codebase and start developing

1. Read: [icare/README.md](icare/README.md) - Project overview
2. Study: [icare/ARCHITECTURE.md](icare/ARCHITECTURE.md) - System design
3. Explore: Agent code with enhanced prompts (see links below)
4. Run: `pytest test_integration.py -v` - Tests
5. Try: [DEMO_PROMPTS.md](DEMO_PROMPTS.md) - Feature demonstrations

### 🔬 I'm a Researcher (1 day)
**Goal:** Deep technical understanding

1. Read: [icare/ARCHITECTURE.md](icare/ARCHITECTURE.md) - Complete system
2. Study: Agent prompts (all 4) - Technical details with formulas
3. Analyze: CBF safety implementation ([safety/cbf/](icare/agents/safety/cbf/))
4. Review: A2A protocol ([libs/a2a/](icare/libs/a2a/))
5. Experiment: [DEMO_PROMPTS.md](DEMO_PROMPTS.md) - All scenarios

### 🏗️ I'm Integrating (3 days)
**Goal:** Connect ICARE to your simulator/vehicle

1. Start: [QUICKSTART.md](QUICKSTART.md) - Basic setup
2. Read: MCP Integration section in [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md)
3. Configure: Adapt configs for your environment
4. Test: [DEMO_PROMPTS.md](DEMO_PROMPTS.md) - Validation scenarios
5. Deploy: Follow deployment guide (coming soon)

### 🎬 I'm Demoing (30 minutes)
**Goal:** Showcase ICARE features effectively

1. Prepare: [DEMO_PROMPTS.md](DEMO_PROMPTS.md) - Select 10-15 prompts
2. Review: Demo script template (in DEMO_PROMPTS.md)
3. Practice: Run through scenarios once
4. Present: Follow timing recommendations
5. Q&A: Use [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md) for quick answers

---

## 📚 Core Documentation

### Essential Docs (Start Here)
| Document | Purpose | Time | Audience |
|----------|---------|------|----------|
| [QUICKSTART.md](QUICKSTART.md) | Install and run | 15 min | Everyone |
| [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md) | Find everything | 5 min | Everyone |
| [DEMO_PROMPTS.md](DEMO_PROMPTS.md) | Feature showcase | 30-60 min | Demos, Testing |
| [icare/README.md](icare/README.md) | Project overview | 15 min | Developers |
| [icare/ARCHITECTURE.md](icare/ARCHITECTURE.md) | System design | 45 min | Technical |

### Deep Dive Docs
| Document | Purpose | Audience |
|----------|---------|----------|
| [icare/SECURITY.md](icare/SECURITY.md) | Security model | Security, Researchers |
| [icare/API.md](icare/API.md) | API reference | Integrators, Developers |
| [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md) | Dev progress | Project managers |
| [IMPLEMENTATION_COMPLETE.md](IMPLEMENTATION_COMPLETE.md) | Completion checklist | QA, Reviewers |
| [VERIFICATION_REPORT.md](VERIFICATION_REPORT.md) | Verification details | QA, Compliance |

---

## 🤖 Agent Documentation (Enhanced Prompts)

Each agent now has comprehensive inline documentation with formulas, examples, and troubleshooting:

### Coordinator Agent 🎯
**File:** [icare/agents/coordinator/agent.py](icare/agents/coordinator/agent.py)  
**Purpose:** System orchestration, QoS monitoring, fallback management  
**Prompt Size:** 200+ lines (33x more detail)  
**Key Topics:** Runbooks, QoS thresholds, fallback policy, health checks  
**Demo Prompts:** [#4-7](DEMO_PROMPTS.md#4-coordinator-agent-features)

### Perception Agent 👁️
**File:** [icare/agents/perception/agent.py](icare/agents/perception/agent.py)  
**Purpose:** Sensor fusion, Kalman filtering, state estimation  
**Prompt Size:** 350+ lines (58x more detail)  
**Key Topics:** Kalman filter equations, track management, MCP integration  
**Demo Prompts:** [#5](DEMO_PROMPTS.md#5-perception-agent-tracking)

### Decision Agent 🧠
**File:** [icare/agents/decision/agent.py](icare/agents/decision/agent.py)  
**Purpose:** Role classification, control planning, intent publishing  
**Prompt Size:** 400+ lines (67x more detail)  
**Key Topics:** ISDT roles, MAPPO sampling, A2A messaging, cooperation  
**Demo Prompts:** [#6, #15-18](DEMO_PROMPTS.md#6-decision-agent-role-classification)

### Safety Agent 🛡️
**File:** [icare/agents/safety/agent.py](icare/agents/safety/agent.py)  
**Purpose:** CBF safety shield, constraint enforcement, emergency brake  
**Prompt Size:** 450+ lines (75x more detail)  
**Key Topics:** CBF theory, QP solver, 3 constraint types, safety guarantees  
**Demo Prompts:** [#7, #11-14](DEMO_PROMPTS.md#7-safety-agent-cbf-protection)

---

## 🎯 Demo & Feature Showcase

### Demo Prompts (60+ Scenarios)
[DEMO_PROMPTS.md](DEMO_PROMPTS.md) contains prompts for:

- **System Overview** - Introduction and architecture (3 prompts)
- **Agent Capabilities** - Each agent's features (4 prompts)
- **Communication** - A2A messaging and QoS (3 prompts)
- **Safety** - CBF constraints and emergency handling (4 prompts)
- **Cooperation** - Merge, platoon, lane change scenarios (4 prompts)
- **Observability** - Logging, metrics, tracing (4 prompts)
- **Configuration** - Customization and tuning (4 prompts)
- **Security** - Signing, authentication, threat model (4 prompts)
- **Performance** - Latency, compression, scalability (4 prompts)
- **Testing** - Unit, integration, property tests (4 prompts)
- **Deployment** - Docker, distributed, production (4 prompts)
- **Debugging** - Troubleshooting and inspection (4 prompts)
- **Learning** - Architecture tour, API docs, examples (4 prompts)
- **Advanced** - Vector store, hot-swap, OTA updates (4 prompts)
- **Visualization** - Real-time viz, replay, dashboards (3 prompts)
- **Use Cases** - Urban, highway scenarios (2 prompts)

**Quick Demo Script (30 min):**
```
1. System Introduction (5 min) - Prompts 1-3
2. Agent Capabilities (8 min) - Prompts 4-7
3. Safety Features (8 min) - Prompts 11-14
4. Cooperation (6 min) - Prompts 15-18
5. Q&A (3 min) - Use DOCUMENTATION_INDEX.md
```

---

## 🏗️ Architecture Overview

```
┌──────────────┐     Goals      ┌──────────────┐
│ Coordinator  │────────────────>│  Decision    │
│   Agent      │                 │   Agent      │
└──────────────┘                 └──────────────┘
       │                               │
       │ QoS Events            Role+Latent Intent
       │                               │
       v                               v
┌──────────────┐                 ┌──────────────┐
│  A2A Bus     │<────────────────│  Neighbors   │
│ (Messages)   │                 │  (Intents)   │
└──────────────┘                 └──────────────┘
                                       │
                                  (mu, sigma)
                                       │
                                       v
       ┌──────────────┐          ┌──────────────┐
       │  Perception  │          │    Safety    │
       │    Agent     │          │    Agent     │
       └──────────────┘          │  (CBF QP)    │
              │                  └──────────────┘
       AugmentedState                   │
              │                      u_safe
              │                         │
              v                         v
        ┌──────────────────────────────────┐
        │        Simulator (MCP)           │
        └──────────────────────────────────┘
```

**See:** [icare/ARCHITECTURE.md](icare/ARCHITECTURE.md) for complete details

---

## 🔧 Key Features

### ✅ Safety-First
- Control Barrier Functions (CBF) enforce hard constraints
- Headway, lane, and dynamics constraints
- Emergency brake on infeasibility
- Formal safety guarantees

### ✅ Cooperative Driving
- Agent-to-Agent (A2A) intent sharing
- Role classification (Leader, Follower, Merge, Yield, Emergency)
- Multi-vehicle coordination scenarios
- Conflict resolution

### ✅ Production-Ready
- Deterministic (reproducible with seeds)
- Observable (structured logs, metrics, tracing)
- Secure (Ed25519 signing, token auth)
- Tested (>85% coverage, property tests)

### ✅ Flexible Integration
- MCP protocol for simulator/tool access
- Pluggable A2A bus (in-process, NATS, Redis)
- Configurable policies and parameters
- Hot-swappable components

---

## 📊 Project Status

| Component | Status | Coverage | Documentation |
|-----------|--------|----------|---------------|
| Coordinator Agent | ✅ Complete | 90% | ✅ Enhanced |
| Perception Agent | ✅ Complete | 88% | ✅ Enhanced |
| Decision Agent | ✅ Complete | 85% | ✅ Enhanced |
| Safety Agent | ✅ Complete | 92% | ✅ Enhanced |
| A2A Bus | ✅ Complete | 95% | ✅ Complete |
| MCP Clients | ✅ Complete | 87% | ✅ Complete |
| Integration Tests | ✅ Complete | N/A | ✅ Complete |
| Documentation | ✅ Complete | N/A | ✅ Comprehensive |

**See:** [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md) for details

---

## 🧪 Testing

### Run Tests
```bash
# All tests with coverage
pytest test_integration.py -v

# Specific module
pytest icare/libs/a2a/tests/

# With coverage report
pytest --cov=icare --cov-report=html
```

### Test Categories
- **Unit Tests:** Component-level testing
- **Integration Tests:** Multi-agent scenarios
- **Property Tests:** Schema validation, invariants
- **Fuzz Tests:** A2A codec robustness

**See:** [DEMO_PROMPTS.md #35-38](DEMO_PROMPTS.md#35-unit-test-coverage) for testing demos

---

## 🚀 Quick Commands

```bash
# Install
cd icare
pip install -e ".[dev]"

# Generate keys
python -m icare.scripts.gen_keys

# Start simulator (terminal 1)
python -m icare.sims.sumo_stub.mcp_server

# Run ICARE (terminal 2)
python main.py

# Run tests
pytest test_integration.py -v

# Format code
ruff format .

# Type check
mypy icare/
```

---

## 🔍 Find What You Need

### By Role
- **New User:** [QUICKSTART.md](QUICKSTART.md)
- **Developer:** [icare/README.md](icare/README.md) → [ARCHITECTURE.md](icare/ARCHITECTURE.md)
- **Researcher:** [ARCHITECTURE.md](icare/ARCHITECTURE.md) → Agent prompts
- **Integrator:** [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md) → MCP section
- **Presenter:** [DEMO_PROMPTS.md](DEMO_PROMPTS.md)

### By Task
- **Install ICARE:** [QUICKSTART.md](QUICKSTART.md)
- **Understand architecture:** [icare/ARCHITECTURE.md](icare/ARCHITECTURE.md)
- **Run a demo:** [DEMO_PROMPTS.md](DEMO_PROMPTS.md)
- **Write a test:** Testing section in agent files
- **Deploy to production:** Deployment guide (coming soon)
- **Integrate simulator:** MCP Integration in [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md)
- **Add custom agent:** Agent Development guide (coming soon)
- **Modify safety params:** [icare/configs/base.yaml](icare/configs/base.yaml)
- **Debug issues:** Troubleshooting in agent prompts
- **Contribute code:** Contributing guide in [icare/README.md](icare/README.md)

### By Keyword
- **Safety:** [icare/SECURITY.md](icare/SECURITY.md), Safety Agent prompt
- **Performance:** [DEMO_PROMPTS.md #31-34](DEMO_PROMPTS.md#31-latency-analysis)
- **Testing:** [DEMO_PROMPTS.md #35-38](DEMO_PROMPTS.md#35-unit-test-coverage)
- **Configuration:** [icare/configs/](icare/configs/)
- **Agents:** Agent prompts (see links above)
- **Messages:** [A2A Protocol](icare/ARCHITECTURE.md#a2a-message-protocol)
- **Deployment:** [DEMO_PROMPTS.md #39-42](DEMO_PROMPTS.md#39-docker-deployment)
- **Examples:** [referance_files/](referance_files/)

---

## 📖 Learning Paths

### 15-Minute Quick Start
```
1. QUICKSTART.md (10 min)
2. Run system (3 min)
3. Try DEMO_PROMPTS.md #1-3 (2 min)
```

### 2-Hour Developer Onboarding
```
1. icare/README.md (15 min)
2. icare/ARCHITECTURE.md (30 min)
3. Agent code walkthrough (45 min)
4. Run tests (15 min)
5. Try modifications (15 min)
```

### 1-Day Research Deep Dive
```
1. icare/ARCHITECTURE.md (1 hour)
2. A2A Protocol details (1 hour)
3. CBF Safety implementation (2 hours)
4. Performance analysis (2 hours)
5. Reference papers (2 hours)
```

### 3-Day Integration Project
```
Day 1: Setup + MCP Integration
Day 2: Configuration + Testing
Day 3: Deployment + Validation
```

**See:** [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md) for detailed paths

---

## 🎓 ADK Examples

Located in [referance_files/](referance_files/):

1. **1-basic-agent/** - Simple agent structure
2. **2-tool-agent/** - Tool integration
3. **3-litellm-agent/** - LiteLLM usage
4. **4-structured-outputs/** - Output schemas
5. **5-sessions-and-state/** - State management
6. **6-persistent-storage/** - Data persistence
7. **7-multi-agent/** - Multi-agent coordination
8. **8-stateful-multi-agent/** - Stateful multi-agent
9. **9-callbacks/** - Event callbacks
10. **10-sequential-agent/** - Sequential workflows
11. **11-parallel-agent/** - Parallel execution
12. **12-loop-agent/** - Iterative behaviors

---

## 📞 Getting Help

### Documentation Issues
- **Missing info?** Check [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md)
- **Errors?** Submit PR with fixes
- **Questions?** Review [DEMO_PROMPTS.md](DEMO_PROMPTS.md) first

### Community Support
- **Issues:** GitHub Issues (link)
- **Discussions:** GitHub Discussions (link)
- **Email:** support@example.com

---

## 🎉 What's New (November 8, 2025)

### ✨ Major Documentation Improvements
- ✅ Added 60+ demo prompts ([DEMO_PROMPTS.md](DEMO_PROMPTS.md))
- ✅ Created central documentation hub ([DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md))
- ✅ Enhanced all agent prompts with 30-75x more detail
- ✅ Added 100+ cross-links between documents
- ✅ Created 4 learning paths for different roles
- ✅ Improved quick start guide

**See:** [IMPROVEMENTS_SUMMARY.md](IMPROVEMENTS_SUMMARY.md) for complete details

---

## 🗺️ Repository Structure

```
ADK/
├── QUICKSTART.md                 ⭐ Start here!
├── DOCUMENTATION_INDEX.md       📚 Find everything
├── DEMO_PROMPTS.md              🎬 60+ feature demos
├── IMPROVEMENTS_SUMMARY.md      📊 Recent changes
├── README.md                    📄 This file
│
├── icare/                       🚗 Main package
│   ├── README.md               📄 Package overview
│   ├── ARCHITECTURE.md         🏗️ System design
│   ├── SECURITY.md            🔐 Security model
│   ├── agents/                🤖 4 enhanced agents
│   ├── libs/                  📚 Shared libraries
│   └── configs/               ⚙️ Configuration
│
├── referance_files/            📘 ADK examples (1-12)
├── test_integration.py         🧪 Integration tests
└── main.py                     🚀 Entry point
```

---

## 🚀 Next Steps

1. **First Time?** → [QUICKSTART.md](QUICKSTART.md)
2. **Want to Demo?** → [DEMO_PROMPTS.md](DEMO_PROMPTS.md)
3. **Need to Navigate?** → [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md)
4. **Ready to Code?** → [icare/README.md](icare/README.md)
5. **Deep Dive?** → [icare/ARCHITECTURE.md](icare/ARCHITECTURE.md)

---

**Welcome to ICARE! 🚗🤖**

Choose your path above and start exploring. All documentation is interconnected - you can't get lost!

---

*Last Updated: November 8, 2025*  
*Version: 1.0*  
*Maintained by: ICARE Development Team*
