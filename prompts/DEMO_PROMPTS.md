# ICARE Demo Prompts - Complete Feature Showcase

This document provides a comprehensive list of demo prompts that showcase all features of the ICARE multi-agent autonomous driving system. Use these prompts in chat form to demonstrate capabilities to stakeholders, customers, or during presentations.

---

## 🚀 Quick Start & System Overview

### 1. System Introduction
**Prompt:** "Give me an overview of the ICARE system architecture and its key components."

**Expected Response:** Overview of the 4 agents, A2A bus, MCP integration, CBF safety, and cooperative driving capabilities.

---

### 2. Installation & Setup
**Prompt:** "How do I install and configure ICARE on my local machine?"

**Expected Response:** Step-by-step installation guide, environment setup, key generation, and verification steps.

---

### 3. Quick Start Demo
**Prompt:** "Run a simple demo showing ICARE controlling a vehicle in a highway scenario."

**Expected Response:** System startup, simulator connection, agent initialization, and basic control loop execution.

---

## 🤖 Agent Capabilities

### 4. Coordinator Agent Features
**Prompt:** "What does the Coordinator Agent do? Show me how it orchestrates the system."

**Expected Response:** System bootstrap, runbook execution, QoS monitoring, and fallback triggering.

**Follow-up:** "Execute the startup runbook and show me the logs."

---

### 5. Perception Agent Tracking
**Prompt:** "Demonstrate how the Perception Agent tracks and predicts neighbor vehicle positions."

**Expected Response:** Kalman filtering, state fusion, uncertainty estimation, and augmented state generation.

**Follow-up:** "Show me the tracking accuracy for a vehicle performing a lane change."

---

### 6. Decision Agent Role Classification
**Prompt:** "How does the Decision Agent classify roles? Show examples of Leader, Follower, and Merge scenarios."

**Expected Response:** ISDT role classification, context analysis, and role transitions.

**Follow-up:** "What happens when a vehicle requests to merge in front of us?"

---

### 7. Safety Agent CBF Protection
**Prompt:** "Demonstrate the Safety Agent's Control Barrier Function. Show how it prevents collisions."

**Expected Response:** CBF formulation, QP solver projection, constraint enforcement, and safety guarantees.

**Follow-up:** "What happens if the Decision Agent proposes an unsafe action?"

---

## 🔄 Inter-Agent Communication

### 8. A2A Message Protocol
**Prompt:** "Explain the A2A intent bus and show me a sample message exchange between vehicles."

**Expected Response:** Message format, role+latent encoding, QSGD quantization, and Ed25519 signing.

**Follow-up:** "How is message integrity and authenticity ensured?"

---

### 9. Intent Publishing & Consumption
**Prompt:** "Show how a vehicle publishes its intent and how neighbors consume it."

**Expected Response:** Intent creation, quantization, signing, publishing, and neighbor processing.

---

### 10. QoS Monitoring & Degradation
**Prompt:** "Simulate network degradation and show how the system responds with QoS-based fallback."

**Expected Response:** QoS metrics (RTT, loss, jitter), threshold detection, and fallback activation.

**Follow-up:** "What is the SLM fallback policy?"

---

## 🛡️ Safety & Reliability

### 11. CBF Constraint Enforcement
**Prompt:** "Show all three CBF constraints in action: headway, lane boundaries, and dynamics."

**Expected Response:** Headway maintenance, lane keeping, and acceleration/jerk limits.

**Follow-up:** "What happens if all constraints cannot be satisfied simultaneously?"

---

### 12. Emergency Brake Scenario
**Prompt:** "Trigger an emergency scenario requiring immediate braking. Show the Safety Agent's response."

**Expected Response:** Threat detection, emergency brake activation, system-wide notification, and recovery.

---

### 13. Multi-Vehicle Collision Avoidance
**Prompt:** "Demonstrate collision avoidance in a complex scenario with 3+ vehicles merging."

**Expected Response:** Multi-agent coordination, intent sharing, safe trajectory planning, and conflict resolution.

---

### 14. Fallback Policy Activation
**Prompt:** "Show what happens when QoS degrades below threshold and the system switches to fallback mode."

**Expected Response:** QoS monitoring, threshold breach detection, SLM policy activation, and conservative behavior.

---

## 🎯 Cooperative Scenarios

### 15. Highway Merge Coordination
**Prompt:** "Demonstrate cooperative highway merging where vehicles negotiate merge points."

**Expected Response:** Merge request, neighbor yield, gap creation, and smooth merge execution.

**Follow-up:** "What if multiple vehicles want to merge simultaneously?"

---

### 16. Platooning Behavior
**Prompt:** "Show Leader-Follower platooning with multiple vehicles maintaining tight formation."

**Expected Response:** Role assignment, headway control, velocity synchronization, and string stability.

**Follow-up:** "How does the platoon handle a sudden leader brake?"

---

### 17. Intersection Negotiation
**Prompt:** "Demonstrate how vehicles negotiate priority at an uncontrolled intersection."

**Expected Response:** Arrival detection, priority assignment, conflict resolution, and safe passage.

---

### 18. Lane Change Coordination
**Prompt:** "Show cooperative lane change where target lane vehicles create space."

**Expected Response:** Lane change intent, neighbor gap adjustment, safe execution, and acknowledgment.

---

## 📊 Observability & Monitoring

### 19. Structured Logging
**Prompt:** "Show me the structured JSON logs and explain the correlation IDs and sequence numbers."

**Expected Response:** Log format, fields, correlation tracking, and distributed tracing.

**Follow-up:** "How do I filter logs for a specific agent or scenario?"

---

### 20. Metrics Dashboard
**Prompt:** "Display the Prometheus metrics endpoint. What metrics are tracked?"

**Expected Response:** Message rates, QoS metrics, CBF solve times, latencies, and projection rates.

**Follow-up:** "Show me a graph of CBF solve time over the last scenario."

---

### 21. OpenTelemetry Tracing
**Prompt:** "Enable distributed tracing and show me a trace span for a complete control cycle."

**Expected Response:** Trace setup, span hierarchy (perception → decision → safety → execution), and timing breakdown.

---

### 22. Health Check Endpoints
**Prompt:** "Check the health status of all agents and MCP servers."

**Expected Response:** Health endpoint responses, status codes, and service availability.

---

## 🔧 Configuration & Customization

### 23. Configuration Management
**Prompt:** "Show me how to modify safety parameters like headway distance and acceleration limits."

**Expected Response:** Config file structure, parameter location, value changes, and reload mechanism.

**Follow-up:** "What's the configuration hierarchy for overrides?"

---

### 24. Custom Runbook Creation
**Prompt:** "Create a custom runbook for a specific test scenario (e.g., emergency vehicle approach)."

**Expected Response:** Runbook structure, step definition, action functions, and execution.

---

### 25. Model Selection
**Prompt:** "Switch from gemini-2.5-flash to a different Gemini model for one of the agents."

**Expected Response:** Model configuration, capabilities comparison, and performance impact.

**Follow-up:** "What models are available and recommended for production?"

---

### 26. Simulator Integration
**Prompt:** "How do I integrate with a real CARLA or SUMO simulator instead of the stub?"

**Expected Response:** MCP server configuration, endpoint setup, snapshot format, and testing.

---

## 🔐 Security Features

### 27. Message Signing & Verification
**Prompt:** "Show how Ed25519 signatures protect A2A messages from tampering."

**Expected Response:** Key generation, signing process, verification, and rejection of invalid signatures.

**Follow-up:** "What happens if a message has an invalid signature?"

---

### 28. Replay Attack Prevention
**Prompt:** "Demonstrate how sequence numbers and timestamps prevent replay attacks."

**Expected Response:** Sequence tracking, timestamp validation, replay detection, and message rejection.

---

### 29. MCP Token Authentication
**Prompt:** "Show how MCP servers authenticate requests using bearer tokens."

**Expected Response:** Token configuration, header validation, and unauthorized access rejection.

---

### 30. Threat Model Review
**Prompt:** "Review the security threat model and show implemented mitigations."

**Expected Response:** Identified threats, defense mechanisms, and remaining risks.

---

## 📈 Performance & Optimization

### 31. Latency Analysis
**Prompt:** "Analyze end-to-end latency from perception to control execution. What are the bottlenecks?"

**Expected Response:** Latency breakdown by component, timing measurements, and optimization opportunities.

**Follow-up:** "What's the target vs. actual latency?"

---

### 32. Message Compression Performance
**Prompt:** "Compare message sizes with and without QSGD-8 quantization."

**Expected Response:** Original size, compressed size, compression ratio, and accuracy impact.

---

### 33. CBF Solver Performance
**Prompt:** "Profile the CBF QP solver. How long does it take under different constraint scenarios?"

**Expected Response:** Solve time distribution, worst-case scenarios, and solver configuration.

**Follow-up:** "Can we switch to a faster solver?"

---

### 34. Scalability Testing
**Prompt:** "Test system performance with 10, 20, and 50 neighboring vehicles."

**Expected Response:** CPU usage, memory consumption, message rate scaling, and performance degradation.

---

## 🧪 Testing & Validation

### 35. Unit Test Coverage
**Prompt:** "Run the test suite and show coverage report for all modules."

**Expected Response:** Test execution, coverage percentages, uncovered lines, and recommendations.

**Follow-up:** "Show me the property-based tests for message encoding."

---

### 36. Fuzz Testing A2A Codec
**Prompt:** "Run fuzz tests on A2A message encoding/decoding with malformed inputs."

**Expected Response:** Fuzz test execution, edge cases discovered, and error handling validation.

---

### 37. Integration Test Scenarios

---

## 🏗️ Hierarchical Multi-Agent System

### 38. Hierarchical Architecture Overview
**Prompt:** "Explain the hierarchical multi-agent architecture with Principal, Parent, and Child agents."

**Expected Response:** Three-tier hierarchy explanation, agent roles, communication via A2A bus, scenario-based coordination.

---

### 39. Principal Agent Orchestration
**Prompt:** "Show me how the Principal Agent orchestrates the entire system and makes strategic decisions."

**Expected Response:** Principal agent responsibilities, scenario selection logic, parent coordination, system health monitoring.

**Follow-up:** "How does the Principal decide which Parent agent to activate?"

---

### 40. Highway Parent Coordination
**Prompt:** "Demonstrate the Highway Parent coordinating a lane change at high speed."

**Expected Response:** Highway Parent receives command, decomposes into tasks, assigns to Tracking/Planning/Control children, aggregates results.

**Follow-up:** "Show the message flow from Principal to Highway Parent to Children."

---

### 41. Urban Parent Complex Navigation
**Prompt:** "Show how the Urban Parent handles a complex intersection with pedestrians and traffic lights."

**Expected Response:** Urban Parent activation, Perception child detects obstacles, Planning child navigates intersection, Safety child validates.

**Follow-up:** "What happens if a pedestrian suddenly enters the crosswalk?"

---

### 42. Emergency Parent Crisis Response
**Prompt:** "Trigger an emergency scenario and show how the Emergency Parent takes immediate control."

**Expected Response:** Emergency detection, Emergency Parent activation, Safety and Control children execute emergency procedures, system recovery.

**Follow-up:** "How fast is the emergency response time?"

---

### 43. Child Agent Task Execution
**Prompt:** "Demonstrate how Child agents execute specific tasks using MCP tools."

**Expected Response:** Tracking Child uses sensor data, Planning Child optimizes trajectory, Control Child executes commands, Perception Child detects objects.

**Follow-up:** "Show the Perception Child integrating with MCP tools for object detection."

---

### 44. Scenario Transitions
**Prompt:** "Show a seamless transition from Highway to Urban scenario as the vehicle enters a city."

**Expected Response:** Highway driving, city detection, smooth transition to Urban Parent, child agent handoff, speed adaptation.

**Follow-up:** "Can scenarios overlap or is there always only one active Parent?"

---

### 45. Multi-Child Coordination
**Prompt:** "Demonstrate multiple Child agents working together on a complex highway overtake maneuver."

**Expected Response:** Tracking tracks neighbors, Planning plans overtake path, Safety validates safety, Control executes, coordination via task dependencies.

---

### 46. A2A Hierarchical Communication
**Prompt:** "Show the A2A message flow in the hierarchical system from Principal down to Children."

**Expected Response:** PrincipalCommand message, ParentTaskAssignment messages, ChildTaskResult messages, ParentStatusReport, message signing and QoS.

**Follow-up:** "How are messages authenticated and protected from tampering?"

---

### 47. Parent Agent Load Balancing
**Prompt:** "Show how the Principal distributes load across multiple Parent agents."

**Expected Response:** Load monitoring, parent selection based on capacity, task distribution, performance optimization.

---

### 48. Child Agent Specialization
**Prompt:** "Explain the specialization of each Child agent type and show their unique capabilities."

**Expected Response:** 
- Tracking Child: Kalman filtering, state estimation
- Planning Child: Trajectory optimization
- Control Child: PID control
- Perception Child: Sensor fusion
- Safety Child: CBF enforcement

---

### 49. System Health Monitoring
**Prompt:** "Display the system health across all three tiers of the hierarchy."

**Expected Response:** Principal system state, Parent status reports, Child task statistics, active agents, completion rates, health status.

---

### 50. Hierarchical vs Flat Architecture
**Prompt:** "Compare the hierarchical multi-agent system with the original flat agent architecture."

**Expected Response:** Scalability benefits, modularity advantages, when to use each, hybrid approaches, performance comparison.

**Follow-up:** "Can I use both architectures together?"

---

### 51. Custom Parent Agent Creation
**Prompt:** "Show me how to create a custom Parent agent for parking scenarios."

**Expected Response:** BaseParentAgent subclass, scenario type definition, task decomposition logic, child selection strategy.

---

### 52. Custom Child Agent Creation
**Prompt:** "Demonstrate creating a custom Child agent for V2V communication."

**Expected Response:** BaseChildAgent subclass, task type definition, MCP tool integration, execution logic, result reporting.

---

### 53. Run Full Hierarchical Demo
**Prompt:** "Run the complete hierarchical multi-agent demo showing all 5 scenarios."

**Expected Response:** 
1. Highway lane change
2. Urban intersection navigation
3. Emergency collision avoidance
4. Scenario transitions
5. Multi-child coordination

---

### 54. Hierarchical Performance Metrics
**Prompt:** "Show performance metrics for the hierarchical system including latencies and throughput."

**Expected Response:** Principal decision latency, Parent coordination time, Child execution time, end-to-end latency, task completion rates.

---

### 55. Fault Tolerance in Hierarchy
**Prompt:** "Demonstrate fault tolerance when a Child agent fails during task execution."

**Expected Response:** Task failure detection, error propagation to Parent, Parent recovery strategy, task reassignment, system resilience.

---

### 56. Priority-Based Task Scheduling
**Prompt:** "Show how priority levels affect task execution across the hierarchy."

**Expected Response:** Priority levels (LOW to EMERGENCY), task scheduling, preemption, emergency priority handling, queue management.

---

### 57. Hierarchical Agent Discovery
**Prompt:** "Show how agents discover each other and register their capabilities."

**Expected Response:** Agent capability declarations, A2A bus subscription, dynamic agent registration, capability matching.

---

### 58. Integration with Existing Agents
**Prompt:** "Demonstrate integrating the hierarchical agents with the existing ICARE flat agents."

**Expected Response:** Hybrid architecture setup, A2A bus sharing, coordinator integration, decision agent coordination, safety agent cooperation.

---

### 59. Real-time Visualization
**Prompt:** "Provide a real-time visualization of the hierarchical agent interactions."

**Expected Response:** Agent state visualization, message flow animation, task execution timeline, system topology diagram.

---

### 60. Production Deployment
**Prompt:** "What are the steps to deploy the hierarchical multi-agent system in production?"

**Expected Response:** Configuration management, resource allocation, monitoring setup, scaling strategy, backup/recovery procedures, testing approach.

---
**Prompt:** "Run all integration tests covering multi-agent coordination scenarios."

**Expected Response:** Test scenarios, pass/fail results, and system behavior validation.

---

### 38. Safety Property Tests
**Prompt:** "Verify that CBF constraints are never violated under random control proposals."

**Expected Response:** Property test execution, invariant checking, and constraint validation.

---

## 🌐 Deployment & Production

### 39. Docker Deployment
**Prompt:** "Build Docker containers for all components and deploy locally."

**Expected Response:** Dockerfile review, image building, container orchestration, and network setup.

**Follow-up:** "How do I deploy to Kubernetes?"

---

### 40. Distributed Deployment
**Prompt:** "Configure the system for distributed deployment with NATS as the A2A bus."

**Expected Response:** NATS setup, agent distribution, network configuration, and testing.

---

### 41. Environment Management
**Prompt:** "Show how to manage configurations for dev, staging, and production environments."

**Expected Response:** Environment-specific configs, secrets management, and deployment automation.

---

### 42. SBOM Generation
**Prompt:** "Generate a Software Bill of Materials for compliance and security auditing."

**Expected Response:** SBOM generation, format (SPDX/CycloneDX), dependency listing, and vulnerability scanning.

---

## 🔍 Debugging & Troubleshooting

### 43. Debug Mode Activation
**Prompt:** "Enable debug logging and show verbose output for all agents."

**Expected Response:** Log level configuration, debug output, and useful debugging information.

---

### 44. Message Flow Inspection
**Prompt:** "Trace a single message through the entire system from publish to consumption."

**Expected Response:** Message lifecycle, transformations, routing, and delivery confirmation.

---

### 45. Error Handling & Recovery
**Prompt:** "Simulate various failure modes (network loss, MCP timeout, invalid message) and show recovery."

**Expected Response:** Error detection, handling strategies, retry logic, and graceful degradation.

---

### 46. State Inspection Tools
**Prompt:** "Provide tools to inspect current agent states, internal queues, and cached data."

**Expected Response:** State dumps, queue lengths, cache contents, and diagnostic utilities.

---

## 🎓 Learning & Documentation

### 47. Code Architecture Tour
**Prompt:** "Give me a guided tour of the codebase structure and key components."

**Expected Response:** Directory layout, module responsibilities, interfaces, and design patterns.

---

### 48. API Documentation
**Prompt:** "Show me the complete API documentation for A2A messages and MCP methods."

**Expected Response:** API reference, message schemas, RPC methods, and usage examples.

---

### 49. Example Scenarios Walkthrough
**Prompt:** "Walk through the reference examples in the ADK examples directory."

**Expected Response:** Example explanations, key concepts, and how they apply to ICARE.

---

### 50. Contributing Guide
**Prompt:** "How do I contribute a new agent or extend existing functionality?"

**Expected Response:** Development setup, coding standards, testing requirements, and PR process.

---

## 🚦 Advanced Features

### 51. Vector Store Integration
**Prompt:** "Show how the vector store is used for intent pattern matching and retrieval."

**Expected Response:** Embedding storage, similarity search, and intent prediction improvement.

---

### 52. Policy Hot-Swapping
**Prompt:** "Demonstrate swapping decision policies at runtime without system restart."

**Expected Response:** Policy interface, hot-reload mechanism, state preservation, and testing.

---

### 53. Multi-Scenario Training
**Prompt:** "Set up multiple scenarios for training and testing different behaviors."

**Expected Response:** Scenario definitions, parameter variations, batch execution, and results analysis.

---

### 54. Human-in-the-Loop Override
**Prompt:** "Show how a human operator can override agent decisions in critical situations."

**Expected Response:** Override interface, safety checks, agent notification, and control handover.

---

### 55. OTA Updates
**Prompt:** "How would Over-The-Air updates work for deployed agents with signed packages?"

**Expected Response:** Update mechanism, signature verification, rollback capability, and zero-downtime deployment.

---

## 📱 Visualization & UI

### 56. Real-Time Visualization
**Prompt:** "Display a real-time visualization of vehicles, intents, and safety constraints."

**Expected Response:** Visualization options, data streaming, UI components, and update frequency.

---

### 57. Scenario Replay
**Prompt:** "Record a scenario and replay it for analysis and debugging."

**Expected Response:** Recording format, storage, replay mechanism, and analysis tools.

---

### 58. Metrics Dashboard
**Prompt:** "Set up a Grafana dashboard for monitoring system metrics."

**Expected Response:** Prometheus setup, Grafana configuration, dashboard panels, and alerting.

---

## 🎯 Use Case Demonstrations

### 59. Urban Driving Scenario
**Prompt:** "Demonstrate cooperative behavior in dense urban traffic with traffic lights and pedestrians."

**Expected Response:** Traffic light detection, pedestrian avoidance, stop-and-go behavior, and multi-agent coordination.

---

### 60. Highway Scenario
**Prompt:** "Show high-speed highway driving with lane changes, merging, and exiting."

**Expected Response:** High-speed control, lane change planning, merge coordination, and exit execution.

---

---

## 📋 How to Use These Prompts

### For Demos:
1. **Start with basics** (Prompts 1-3) to set context
2. **Show agent capabilities** (Prompts 4-7) to demonstrate core features
3. **Highlight safety** (Prompts 11-14) to emphasize reliability
4. **Demonstrate cooperation** (Prompts 15-18) to show value proposition
5. **Deep dive** into specific features based on audience interest

### For Testing:
- Use prompts 35-38 for validation
- Use prompts 43-46 for debugging
- Use prompts 31-34 for performance evaluation

### For Training:
- Use prompts 47-50 for onboarding
- Reference ADK examples alongside ICARE features
- Build from simple to complex scenarios

### For Sales/Marketing:
- Focus on prompts 15-18 (cooperative scenarios)
- Highlight 11-14 (safety features)
- Show 56-58 (visualization and monitoring)

---

## 🎬 Demo Script Template

```
1. Introduction (5 min)
   - Prompt 1: System overview
   - Prompt 2: Quick architecture walkthrough

2. Core Capabilities (10 min)
   - Prompt 4: Coordinator orchestration
   - Prompt 6: Role classification demo
   - Prompt 11: CBF safety demonstration

3. Cooperative Driving (10 min)
   - Prompt 15: Highway merge
   - Prompt 16: Platooning
   - Prompt 18: Lane change coordination

4. Safety & Reliability (10 min)
   - Prompt 12: Emergency brake
   - Prompt 13: Multi-vehicle collision avoidance
   - Prompt 27: Message security

5. Observability (5 min)
   - Prompt 19: Structured logging
   - Prompt 20: Metrics dashboard
   - Prompt 21: Distributed tracing

6. Q&A and Custom Scenarios (10 min)
   - Address specific questions
   - Run custom scenarios based on interests
```

---

## 🔗 Related Documentation

- **[QUICKSTART.md](QUICKSTART.md)** - Getting started guide
- **[ARCHITECTURE.md](icare/ARCHITECTURE.md)** - System architecture
- **[SECURITY.md](icare/SECURITY.md)** - Security model
- **[API.md](icare/API.md)** - API documentation
- **[README.md](icare/README.md)** - Main README
- **[ADK Examples](referance_files/)** - Reference implementations

---

## 💡 Tips for Effective Demos

1. **Start Simple**: Begin with basic scenarios before complex ones
2. **Show, Don't Tell**: Use live execution rather than static slides
3. **Highlight Safety**: Always emphasize safety-first approach
4. **Use Visualization**: Enable real-time visualization when possible
5. **Monitor Metrics**: Keep metrics dashboard visible during demos
6. **Prepare Fallbacks**: Have recorded scenarios as backup
7. **Encourage Interaction**: Let audience suggest scenarios
8. **Tell Stories**: Frame features as solving real problems

---

**Version:** 1.0  
**Last Updated:** November 8, 2025  
**Maintainer:** ICARE Development Team
