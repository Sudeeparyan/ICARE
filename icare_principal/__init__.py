"""
ICARE Principal Agent Package for ADK Web Interface

This package provides a hierarchical multi-agent structure for the ICARE autonomous
driving system, making it visible and interactive through Google ADK web interface.

Architecture:
┌─────────────────────────────────────┐
│     Principal Agent (Top Level)     │
│   Global Orchestrator & Monitor     │
└────────────┬────────────────────────┘
             │
    ┌────────┴────────┬───────────┐
    ▼                 ▼           ▼
┌─────────┐    ┌──────────┐  ┌──────────┐
│ Highway │    │  Urban   │  │Emergency │
│ Parent  │    │  Parent  │  │  Parent  │
└────┬────┘    └────┬─────┘  └────┬─────┘
     │              │             │
   Children       Children     Children
   ───────       ────────     ────────
   • Track       • Percep    • Safety
   • Plan        • Plan      • Control
   • Control     • Safety

Usage with ADK Web:
    1. Start: adk web
    2. Open: http://localhost:8000
    3. Select: icare_principal from dropdown
    4. Interact: Chat with Principal Agent to see hierarchy

The Principal Agent provides visibility into:
- Which agents are active
- Current scenario (Highway/Urban/Emergency)
- Agent health and status
- Task execution flow
- Inter-agent communication
"""

# Import the root agent for ADK discovery
from .agent import root_agent

__all__ = ["root_agent"]
