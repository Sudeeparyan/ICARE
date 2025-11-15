"""Tests for Principal Agent."""

import pytest
import asyncio
from icare_principal.agent import principal_agent


class TestPrincipalAgent:
    """Test Principal Agent functionality."""

    def test_principal_agent_exists(self):
        """Test that principal agent is defined."""
        assert principal_agent is not None
        assert principal_agent.name == "icare_principal"

    def test_principal_has_sub_agents(self):
        """Test that principal has sub-agents (parents)."""
        assert len(principal_agent.sub_agents) >= 3
        agent_names = [agent.name for agent in principal_agent.sub_agents]
        assert "highway_parent" in agent_names
        assert "urban_parent" in agent_names
        assert "emergency_parent" in agent_names

    def test_principal_has_tools(self):
        """Test that principal has coordination tools."""
        assert len(principal_agent.tools) > 0
        tool_names = [tool.name for tool in principal_agent.tools]
        assert "check_system_health" in tool_names
        assert "switch_scenario" in tool_names

    def test_principal_description(self):
        """Test principal agent description."""
        assert "Principal Agent" in principal_agent.description
        assert "orchestrator" in principal_agent.description.lower()

    def test_principal_instruction(self):
        """Test principal agent instruction."""
        instruction = principal_agent.instruction
        assert "Principal Agent" in instruction
        assert "highway_parent" in instruction.lower()
        assert "urban_parent" in instruction.lower()
        assert "emergency_parent" in instruction.lower()


@pytest.mark.asyncio
class TestPrincipalCoordination:
    """Test Principal coordination capabilities."""

    async def test_system_health_check(self):
        """Test system health check functionality."""
        from icare_principal.tools import check_system_health

        result = check_system_health()
        assert result is not None
        assert "status" in result or isinstance(result, str)

    async def test_get_active_agents(self):
        """Test getting active agents."""
        from icare_principal.tools import get_active_agents

        result = get_active_agents()
        assert result is not None

    async def test_get_scenario_status(self):
        """Test getting scenario status."""
        from icare_principal.tools import get_scenario_status

        result = get_scenario_status()
        assert result is not None
