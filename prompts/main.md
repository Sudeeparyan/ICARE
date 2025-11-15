# ICARE Multi‑Agent Implementation — Copilot Prompt (Python + Google ADK + MCP + A2A)

> **Goal:** Generate production‑grade code in Python that builds a *multi‑agent* system for ICARE (Intelligent Cooperative Autonomous Reasoning Engine) using **Google ADK** for agent scaffolding and orchestration, **MCP** (Model Context Protocol) for standardized tool/data access and secure model/runtime integration, and an **A2A (Agent‑to‑Agent) intent bus** for inter‑agent messaging. Target: offline‑capable, safety‑first, cloud‑optional. Deliver runnable code, tests, and infra artifacts.

---

## 0) Guardrails for the LLM (follow strictly)

When you generate code or config:

* **Language & runtime:** Python 3.11+. Prefer `uv`/`pip-tools` or `poetry` for pinning. Type‑hint everything. `ruff` + `mypy` clean. No unused deps.
* **Frameworks:** Use **Google ADK (Python)** for agent structure. Use **MCP** clients/servers for tools and data. Follow **A2A** section below for inter‑agent protocol.
* **Determinism:** All components must have deterministic seeds. Include `SEED=42` and `numpy`, `random`, `torch`/`jax` seeds when relevant.
* **Modularity:** Each agent is a package with `__init__.py`, `agent.py`, `tools/`, `policies/`, `schemas/`, `tests/`.
* **Observability:** Structured logs (JSON) with `loguru` or stdlib `logging` + OpenTelemetry hooks. Every network call, MCP call, and A2A publish/consume is logged with correlation IDs and message sequence numbers.
* **Security:** All network listeners bind to `127.0.0.1` by default; TLS and API token env vars supported; never hardcode secrets. MCP servers require tokens; A2A messages are signed (see schema).
* **Safety:** Include CBF safety‑shield interface and a conservative fallback policy (`SLM`) wired but mocked for now. Unit tests must validate safety hooks are invoked.
* **Docs:** Generate `README.md` with usage, `ARCHITECTURE.md` with diagrams, `SECURITY.md` with threat model, and `API.md` for A2A.
* **Tests:** Pytest with >85% coverage for core logic; include property tests for schemas and fuzz tests for A2A decoding.
* **CI:** GitHub Actions with lint, typecheck, tests, and container build (GHCR). SBOM via `syft`.

---

## 1) System Overview (what to build)

**High‑level:**

* **Coordinator Agent (CA):** Orchestrates tasks, topology, and policies. Owns runbooks, deployment recipes, and policy routing. Publishes **intention** goals to others.
* **Perception Agent (PA):** Ingests simulated/environment telemetry, fuses state, and exposes MCP tools to query sensed objects.
* **Decision Agent (DA):** Implements the ISDT‑style role + latent intent predictor and MAPPO‑style distributional sampler. Consumes neighbor intents.
* **Safety Agent (SA):** Implements **CBF** QP projection and rule masks; final arbiter for control commands.
* **A2A Bus:** A local pub/sub for compact **Role+Latent** intent messages with QoS metadata, sequence, and signature.
* **MCP Tooling:** Shared MCP servers for filesystem, vector store, sim control, and metrics storage. Clients inside each agent.

**Initial environment:** local dev (Linux/macOS/WSL), Python 3.11, Docker for optional services.

---

## 2) Repository Layout (create exactly)

```
icare/
  pyproject.toml
  uv.lock                        # or poetry.lock
  README.md
  ARCHITECTURE.md
  SECURITY.md
  API.md
  .github/workflows/ci.yml
  configs/
    base.yaml
    a2a.yaml
    logging.yaml
  libs/
    mcp_clients/
      __init__.py
      filesystem_client.py
      vectorstore_client.py
      sim_client.py
    a2a/
      __init__.py
      bus.py
      codecs.py
      schemas.py
      signing.py
      qos.py
  agents/
    coordinator/
      __init__.py
      agent.py
      runbooks.py
      policies/
        __init__.py
        routing.py
      tests/
        test_coordinator.py
    perception/
      __init__.py
      agent.py
      tools/
        __init__.py
        detections.py
      tests/
        test_perception.py
    decision/
      __init__.py
      agent.py
      policies/
        __init__.py
        isdt_role.py
        sampler_dist.py
      tests/
        test_decision.py
    safety/
      __init__.py
      agent.py
      cbf/
        __init__.py
        qp.py
        constraints.py
      tests/
        test_safety.py
  sims/
    carla_stub/
      server.py
      mcp_server.py
    sumo_stub/
      server.py
      mcp_server.py
  scripts/
    dev_bootstrap.sh
    run_local.sh
    gen_sbom.sh
```

---

## 3) Configuration Contracts

Create `configs/base.yaml` with:

```yaml
seed: 42
runtime:
  debug: true
  log_level: INFO
  otel:
    enabled: true
    endpoint: http://localhost:4317
mcp:
  servers:
    filesystem:
      endpoint: http://127.0.0.1:7001
      token_env: MCP_FS_TOKEN
    vectorstore:
      endpoint: http://127.0.0.1:7002
      token_env: MCP_VS_TOKEN
    sim:
      endpoint: http://127.0.0.1:7010
      token_env: MCP_SIM_TOKEN

agents:
  coordinator:
    bind: 127.0.0.1
    port: 7100
  perception:
    bind: 127.0.0.1
    port: 7101
  decision:
    bind: 127.0.0.1
    port: 7102
  safety:
    bind: 127.0.0.1
    port: 7103
```

**A2A config** `configs/a2a.yaml`:

```yaml
bus:
  impl: inproc               # inproc | nats | redis | kafka
  inproc:
    buffer_size: 2048
security:
  signing: ed25519
  pubkey_env: A2A_PUBKEY
  privkey_env: A2A_PRIVKEY
schema:
  latent_dim: 32
  compress: qsgd8           # none|qsgd8|qsgd4
qos:
  max_jitter_ms: 120
  warn_loss_rate: 0.15
```

---

## 4) A2A Message Schema (generate code and validation)

**Topic:** `icare.intent.v1`

**Binary envelope:** protobuf or flatbuffers (LLM: generate both IDL and Python codec)

**Canonical fields:**

* `agent_id: uint32`
* `role: uint8` (0=Follower,1=Leader,2=MergeRequester,3=Yield,4=Emergency)
* `latent_q: int8[latent_dim]` (quantized latent)
* `seq: uint32` (monotonic per agent)
* `ts_unix_ms: uint64`
* `qos: { rtt_ms:uint16, loss_pct:uint8, jitter_ms:uint16 }`
* `sig: bytes` (ed25519 signature over header+payload)

**Constraints:** max 120 bytes; end‑to‑end signed; reject if clock skew > 250 ms; drop if invalid signature; emit structured error.

**LLM task:**

1. Generate protobuf `.proto` and flatbuffers schema; compile Python bindings.
2. Implement `libs/a2a/codecs.py` round‑trip encode/decode with fuzz tests.
3. Implement `libs/a2a/signing.py` with ed25519; include deterministic test vectors.

---

## 5) MCP Integration (clients + local servers)

**MCP clients (inside agents):**

* `filesystem_client.py`: read/write experiment configs and logs.
* `vectorstore_client.py`: store/retrieve embeddings for intent patterns.
* `sim_client.py`: call sim step/reset, publish world state snapshots.

**Local MCP servers (in `sims/*/mcp_server.py`):**

* Expose tools:

  * `sim.reset(world_id: str) -> ok`
  * `sim.step(actions: dict) -> {observations}`
  * `sim.snapshot() -> bytes` (msgpack)
* Auth: token header `Authorization: Bearer <token>`.
* Transport: HTTP + JSON‑RPC 2.0 / SSE for streaming.

**LLM task:**

* Scaffold Python MCP clients using async `httpx` and `pydantic` models.
* Provide graceful retry with exponential backoff and circuit breaker.
* Add CLI `icare-simctl` to reset/step/view snapshot.

---

## 6) Agents — responsibilities & skeletons

### 6.1 Coordinator Agent

* Bootstraps the system (loads configs, seeds, starts bus), resolves topology, and executes runbooks.
* Translates high‑level tasks to **Goal Intents** for DA; monitors QoS and triggers fallbacks.
* **LLM:** Generate `agents/coordinator/agent.py` with:

  * `Coordinator.run()` main loop
  * `publish_goal(goal: GoalSpec)` to A2A
  * `on_metric(event)` handlers for loss/jitter spikes
  * graceful shutdown

### 6.2 Perception Agent

* Subscribes to sim snapshots via MCP, fuses state, and publishes `AugmentedState` to DA via local queue (not A2A).
* **LLM:** Generate `agents/perception/agent.py`:

  * `fetch_snapshot()` with MCP
  * simple tracker (Kalman)
  * `AugmentedState(state, last_action, neighbor_cache, delay_stats)`

### 6.3 Decision Agent

* Consumes `AugmentedState` and neighbor intents from A2A; outputs `(mu, sigma)` for control; emits own intent (Role+Latent quantized).
* **LLM:** Generate `agents/decision/agent.py` with pluggable policies:

  * `policies/isdt_role.py` (role classifier with placeholder linear head)
  * `policies/sampler_dist.py` (distributional sampler with tanh squashing)
  * quantization utilities (qsgd8) for `latent` → `latent_q`

### 6.4 Safety Agent

* Receives candidate control `(mu, sigma)` and projects via **CBF** QP into safe action; owns rule masks and emergency brake.
* **LLM:** Generate `agents/safety/agent.py` and `cbf/qp.py`:

  * small convex QP with `cvxopt` or `osqp` backend
  * constraints: headway, lane boundaries, accel/jerk caps
  * `validate(action, state) -> safe_action, diagnostics`

---

## 7) In‑Process A2A Bus (default)

* Implement `libs/a2a/bus.py` with async pub/sub, ring buffer, backpressure.
* Provide adapters for `nats` and `redis` but default to `inproc`.
* QoS monitor computes rolling RTT, jitter, loss; emits events to Coordinator.

**LLM:** Create property‑based tests for ordering, dedup, and jitter injection.

---

## 8) Safety & Fallback Wiring

* Interface `SafetyGuard` invoked on **every** control.
* Fallback `SLMPolicy` exposes `propose_safe_action(state)` used when QoS > thresholds or model health check fails.
* Coordinator triggers canary mode and rollback knobs (feature flags in `configs/base.yaml`).

**LLM:** Include hooks and a mock `SLMPolicy` (PID cruise) with tests.

---

## 9) Observability & Telemetry

* JSON logs with fields: `ts, level, agent, msg, seq, rtt, loss, jitter, intent_hash`.
* Trace spans: `mcp.call`, `a2a.encode`, `a2a.decode`, `cbf.qp`.
* Metrics: Prometheus style (`/metrics`) for message rate, loss, jitter, qp_time_ms.

**LLM:** Provide a tiny FastAPI endpoint in each agent for health and metrics.

---

## 10) CLI & Make Targets

Create `scripts/dev_bootstrap.sh` to install deps; `scripts/run_local.sh` to start all agents + stub sim; `scripts/gen_sbom.sh` to emit SBOM.

**Makefile targets (or Hatch tasks):**

* `make setup` — create venv, install, pre‑commit
* `make run` — launch agents and sim
* `make test` — run tests with coverage
* `make lint` — ruff + mypy
* `make sbom` — syft packages

---

## 11) End‑to‑End Scenario (what the demo must do)

1. Start stub simulator (SUMO/CARLA stub). It streams a simple multi‑vehicle merge scenario.
2. Perception Agent fuses snapshot and publishes `AugmentedState`.
3. Decision Agent computes role (Leader/Follower/MergeRequester) + latent, quantizes it, signs, and publishes on A2A.
4. Decision Agent also outputs `(mu, sigma)`; Safety Agent projects action via CBF; emits final `u_safe`.
5. Coordinator logs QoS and, if `loss > 15%` or `jitter > 120ms`, flips to `SLMPolicy` fallback and records the event.
6. All actions and intents are logged; tests assert safety projection occurs and A2A packets round‑trip correctly.

---

## 12) Data Schemas (Pydantic)

* `AugmentedState`: ego pose/vel, neighbor tracks, last_action, delay stats.
* `GoalSpec`: high‑level intent (target lane, target speed range, merge window).
* `ControlProposal`: `mu: Vec`, `sigma: Vec`, `timestamp`.
* `SafetyReport`: constraint slacks, qp_status, projected_action.

**LLM:** Generate Pydantic models and JSON schema export to `API.md`.

---

## 13) Security & Threat Model (initial)

* Threats: replay attacks on A2A, message forgery, prompt injection via MCP file content, DoS on bus.
* Controls: ed25519 signatures, seq+ts windows, content scanning for MCP tool outputs, rate limits, circuit breakers.
* Keys loaded from env only; provide `scripts/gen_keys.py`.

**LLM:** Create `SECURITY.md` with these items and a checklist.

---

## 14) Tests to auto‑generate

* **Schema round‑trip**: encode/decode random valid messages (1000 cases).
* **Signature**: invalid sig rejected; tamper tests.
* **QoS**: synthetic loss/jitter; ensure fallback triggers and recovers.
* **CBF**: property test that headway constraint never violated under random proposals.
* **MCP**: simulated network failures; retries and circuit‑breaker recoveries.

---

## 15) Diagrams (Mermaid to include in ARCHITECTURE.md)

```mermaid
flowchart TB
  subgraph CoordinatedSystem
    CA[Coordinator]
    PA[Perception]
    DA[Decision]
    SA[Safety]
    BUS[(A2A Bus)]
    SIM[(Simulator MCP Server)]
  end
  CA -- goals --> DA
  PA -- AugmentedState --> DA
  DA -- Role+Latent --> BUS
  BUS -- Neighbor Intents --> DA
  DA -- (mu,sigma) --> SA
  SA -- u_safe --> SIM
  PA -- snapshot --> SIM
```

---

## 16) Step‑By‑Step Build Runbook (what Copilot should do now)

1. **Scaffold repo:** create folders/files exactly as in §2, add `pyproject.toml` with `adk`, `pydantic`, `httpx`, `fastapi`, `uvicorn`, `protobuf`, `ed25519`, `numpy`, `scipy`, `osqp` (or `cvxopt`), `loguru`, `opentelemetry-sdk`, `pytest`, `hypothesis`.
2. **Generate A2A schemas and codecs** (§4) + tests.
3. **Implement in‑proc A2A bus** (§7) with QoS metrics.
4. **Write MCP clients** (§5) and stub MCP servers in `sims/*` with three tools.
5. **Implement agents** (§6) with minimal logic but correct interfaces and logging.
6. **Wire safety** (§8) with a simple CBF: headway `h(x) = d - d_min(v)` and lateral bounds.
7. **Create CLIs & scripts** (§10) and dockerfiles for MCP servers.
8. **Observability** (§9): expose `/healthz` and `/metrics` in each agent.
9. **Docs & diagrams** (§15): generate files and include Mermaid.
10. **CI**: author `.github/workflows/ci.yml` with matrix for 3.11/3.12, cache, lint, typecheck, tests, SBOM.

**Deliverables when `make run` executes:** console shows agents starting, QoS metrics, intents being published, CBF projection stats, and simulator receiving `u_safe`.

---

## 17) Non‑Functional Targets (acceptance)

* **Latency:** A2A encode+sign+publish < 1 ms (local); CBF QP < 10 ms median.
* **Robustness:** No crashes with 20% packet loss and 100 ms jitter in test harness.
* **Security:** All messages signed; invalid signatures rejected; tokens required for MCP.
* **Docs:** All docs present and accurate; code has docstrings.

---

## 18) Stretch: Swap A2A transport

* Provide `nats` and `redis` adapters; choose via `configs/a2a.yaml`. Include connection pooling and backpressure.
* Include perf benchmark script to compare inproc vs nats vs redis.

---

## 19) What to stub (now) vs implement (later)

* **Now:** schemas, codecs, bus, MCP stubs, agent loops, CBF minimal constraints, tests, docs.
* **Later:** real ISDT/Transformer, real MAPPO sampler, real sim adapters (CARLA/SUMO), signed OTA, distributed deployment.

---

## 20) Example Code Snippets to Generate

### 20.1 A2A signing extract

```python
@dataclass(slots=True)
class Intent:
    agent_id: int
    role: int
    latent_q: bytes  # length = 32
    seq: int
    ts_unix_ms: int
    qos: QosMeta

    def sign(self, sk: ed25519.SigningKey) -> bytes:
        payload = self._to_bytes()
        return sk.sign(payload)
```

### 20.2 CBF QP interface

```python
def project_action(state: VehicleState, u_prop: np.ndarray) -> tuple[np.ndarray, CbfDiagnostics]:
    # Minimize ||u - u_prop||^2 subject to A u <= b (barrier constraints)
    # Returns (u_safe, diagnostics)
    ...
```

---

## 21) How to Run (expected README content)

```bash
make setup
make run   # starts MCP sim servers + four agents
open http://localhost:7100/metrics
pytest -q
```

---

## 22) Commit Checklist

* [ ] All configs present; secrets via env.
* [ ] Lint + typecheck pass.
* [ ] Tests: schemas, bus, safety, mcp.
* [ ] Docs & diagrams rendered.
* [ ] CI green; SBOM attached.

---

### Final instruction to Copilot

> Use this prompt as the single source of truth. Create the repository exactly as specified, generate code for every placeholder, keep dependencies minimal, and ensure the project runs end‑to‑end locally with stub simulators, signed A2A messages, MCP tooling, and CBF safety projection.
