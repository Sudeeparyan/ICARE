"""Tests for Parent Agents."""

import pytest
from icare_principal.parent_agents import (
    highway_parent,
    urban_parent,
    emergency_parent,
)


class TestHighwayParent:
    """Test Highway Parent Agent."""

    def test_highway_parent_exists(self):
        """Test that highway parent is defined."""
        assert highway_parent is not None
        assert highway_parent.name == "highway_parent"

    def test_highway_has_sub_agents(self):
        """Test that highway parent has child agents."""
        assert len(highway_parent.sub_agents) >= 3
        agent_names = [agent.name for agent in highway_parent.sub_agents]
        assert "tracking_child" in agent_names
        assert "planning_child" in agent_names
        assert "control_child" in agent_names

    def test_highway_description(self):
        """Test highway parent description."""
        assert "highway" in highway_parent.description.lower()


class TestUrbanParent:
    """Test Urban Parent Agent."""

    def test_urban_parent_exists(self):
        """Test that urban parent is defined."""
        assert urban_parent is not None
        assert urban_parent.name == "urban_parent"

    def test_urban_has_sub_agents(self):
        """Test that urban parent has child agents."""
        assert len(urban_parent.sub_agents) >= 3
        agent_names = [agent.name for agent in urban_parent.sub_agents]
        assert "perception_child" in agent_names
        assert "planning_child" in agent_names
        assert "safety_child" in agent_names

    def test_urban_description(self):
        """Test urban parent description."""
        assert "urban" in urban_parent.description.lower()


class TestEmergencyParent:
    """Test Emergency Parent Agent."""

    def test_emergency_parent_exists(self):
        """Test that emergency parent is defined."""
        assert emergency_parent is not None
        assert emergency_parent.name == "emergency_parent"

    def test_emergency_has_sub_agents(self):
        """Test that emergency parent has child agents."""
        assert len(emergency_parent.sub_agents) >= 2
        agent_names = [agent.name for agent in emergency_parent.sub_agents]
        assert "safety_child" in agent_names
        assert "control_child" in agent_names

    def test_emergency_description(self):
        """Test emergency parent description."""
        assert "emergency" in emergency_parent.description.lower()
