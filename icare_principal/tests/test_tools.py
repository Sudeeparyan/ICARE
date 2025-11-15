"""Tests for coordination tools."""

import pytest
from icare_principal.tools import (
    check_system_health,
    get_agent_status,
    get_scenario_status,
    switch_scenario,
    coordinate_parents,
    get_active_agents,
)


class TestHealthMonitoring:
    """Test health monitoring tools."""

    def test_check_system_health(self):
        """Test system health check."""
        result = check_system_health()
        assert result is not None
        assert isinstance(result, (str, dict))

    def test_get_agent_status_principal(self):
        """Test getting principal agent status."""
        result = get_agent_status("principal")
        assert result is not None

    def test_get_agent_status_highway(self):
        """Test getting highway parent status."""
        result = get_agent_status("highway_parent")
        assert result is not None

    def test_get_agent_status_invalid(self):
        """Test getting status of invalid agent."""
        result = get_agent_status("invalid_agent")
        assert "not found" in result.lower() or "unknown" in result.lower()


class TestScenarioManagement:
    """Test scenario management tools."""

    def test_get_scenario_status(self):
        """Test getting current scenario status."""
        result = get_scenario_status()
        assert result is not None
        assert isinstance(result, str)

    def test_switch_scenario_highway(self):
        """Test switching to highway scenario."""
        result = switch_scenario("highway")
        assert result is not None
        assert "highway" in result.lower()

    def test_switch_scenario_urban(self):
        """Test switching to urban scenario."""
        result = switch_scenario("urban")
        assert result is not None
        assert "urban" in result.lower()

    def test_switch_scenario_emergency(self):
        """Test switching to emergency scenario."""
        result = switch_scenario("emergency")
        assert result is not None
        assert "emergency" in result.lower()

    def test_switch_scenario_invalid(self):
        """Test switching to invalid scenario."""
        result = switch_scenario("invalid_scenario")
        assert "error" in result.lower() or "invalid" in result.lower()


class TestCoordination:
    """Test coordination tools."""

    def test_coordinate_parents_basic(self):
        """Test basic parent coordination."""
        result = coordinate_parents("lane_change")
        assert result is not None

    def test_get_active_agents(self):
        """Test getting active agents."""
        result = get_active_agents()
        assert result is not None
        assert isinstance(result, str)
