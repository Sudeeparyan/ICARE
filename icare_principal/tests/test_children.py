"""Tests for Child Agents."""

import pytest
from icare_principal.child_agents import (
    tracking_child,
    planning_child,
    control_child,
    perception_child,
    safety_child,
)


class TestTrackingChild:
    """Test Tracking Child Agent."""

    def test_tracking_child_exists(self):
        """Test that tracking child is defined."""
        assert tracking_child is not None
        assert tracking_child.name == "tracking_child"

    def test_tracking_description(self):
        """Test tracking child description."""
        assert "tracking" in tracking_child.description.lower()


class TestPlanningChild:
    """Test Planning Child Agent."""

    def test_planning_child_exists(self):
        """Test that planning child is defined."""
        assert planning_child is not None
        assert planning_child.name == "planning_child"

    def test_planning_description(self):
        """Test planning child description."""
        assert "planning" in planning_child.description.lower()


class TestControlChild:
    """Test Control Child Agent."""

    def test_control_child_exists(self):
        """Test that control child is defined."""
        assert control_child is not None
        assert control_child.name == "control_child"

    def test_control_description(self):
        """Test control child description."""
        assert "control" in control_child.description.lower()


class TestPerceptionChild:
    """Test Perception Child Agent."""

    def test_perception_child_exists(self):
        """Test that perception child is defined."""
        assert perception_child is not None
        assert perception_child.name == "perception_child"

    def test_perception_description(self):
        """Test perception child description."""
        assert "perception" in perception_child.description.lower()


class TestSafetyChild:
    """Test Safety Child Agent."""

    def test_safety_child_exists(self):
        """Test that safety child is defined."""
        assert safety_child is not None
        assert safety_child.name == "safety_child"

    def test_safety_description(self):
        """Test safety child description."""
        assert "safety" in safety_child.description.lower()
