"""Tests for utility functions."""

import pytest
from icare_principal.utils import (
    format_agent_stats,
    calculate_success_rate,
    validate_agent_id,
    get_agent_level_from_id,
    format_timestamp_ms,
    merge_dicts,
)


class TestStatisticsFormatting:
    """Test statistics formatting utilities."""

    def test_format_agent_stats_complete(self):
        """Test formatting complete agent statistics."""
        stats = {
            "agent_id": 100,
            "agent_level": "PARENT",
            "scenario": "HIGHWAY",
            "active": True,
            "active_children": 3,
            "pending_tasks": 2,
            "tasks_completed": 42,
            "tasks_failed": 1,
            "avg_execution_time_ms": 123.45,
        }
        result = format_agent_stats(stats)
        assert "Agent ID: 100" in result
        assert "PARENT" in result
        assert "HIGHWAY" in result

    def test_format_agent_stats_minimal(self):
        """Test formatting minimal agent statistics."""
        stats = {"agent_id": 1}
        result = format_agent_stats(stats)
        assert "Agent ID: 1" in result

    def test_calculate_success_rate_perfect(self):
        """Test success rate calculation with perfect record."""
        rate = calculate_success_rate(100, 0)
        assert rate == 100.0

    def test_calculate_success_rate_partial(self):
        """Test success rate calculation with some failures."""
        rate = calculate_success_rate(80, 20)
        assert rate == 80.0

    def test_calculate_success_rate_zero(self):
        """Test success rate with no tasks."""
        rate = calculate_success_rate(0, 0)
        assert rate == 100.0


class TestAgentIDValidation:
    """Test agent ID validation utilities."""

    def test_validate_principal_id_valid(self):
        """Test validating valid principal ID."""
        assert validate_agent_id(1, "PRINCIPAL") is True
        assert validate_agent_id(50, "PRINCIPAL") is True
        assert validate_agent_id(99, "PRINCIPAL") is True

    def test_validate_principal_id_invalid(self):
        """Test validating invalid principal ID."""
        assert validate_agent_id(0, "PRINCIPAL") is False
        assert validate_agent_id(100, "PRINCIPAL") is False

    def test_validate_parent_id_valid(self):
        """Test validating valid parent ID."""
        assert validate_agent_id(100, "PARENT") is True
        assert validate_agent_id(500, "PARENT") is True
        assert validate_agent_id(999, "PARENT") is True

    def test_validate_parent_id_invalid(self):
        """Test validating invalid parent ID."""
        assert validate_agent_id(99, "PARENT") is False
        assert validate_agent_id(1000, "PARENT") is False

    def test_validate_child_id_valid(self):
        """Test validating valid child ID."""
        assert validate_agent_id(1000, "CHILD") is True
        assert validate_agent_id(5000, "CHILD") is True

    def test_validate_child_id_invalid(self):
        """Test validating invalid child ID."""
        assert validate_agent_id(999, "CHILD") is False

    def test_get_agent_level_principal(self):
        """Test getting agent level for principal."""
        assert get_agent_level_from_id(1) == "PRINCIPAL"
        assert get_agent_level_from_id(50) == "PRINCIPAL"

    def test_get_agent_level_parent(self):
        """Test getting agent level for parent."""
        assert get_agent_level_from_id(100) == "PARENT"
        assert get_agent_level_from_id(500) == "PARENT"

    def test_get_agent_level_child(self):
        """Test getting agent level for child."""
        assert get_agent_level_from_id(1000) == "CHILD"
        assert get_agent_level_from_id(5000) == "CHILD"

    def test_get_agent_level_invalid(self):
        """Test getting agent level for invalid ID."""
        assert get_agent_level_from_id(0) == "UNKNOWN"


class TestTimestampFormatting:
    """Test timestamp formatting utilities."""

    def test_format_timestamp_ms(self):
        """Test formatting timestamp in milliseconds."""
        # Example timestamp: 2025-01-01 00:00:00.000
        ts_ms = 1735689600000
        result = format_timestamp_ms(ts_ms)
        assert isinstance(result, str)
        assert len(result) > 0


class TestDictionaryMerging:
    """Test dictionary merging utilities."""

    def test_merge_dicts_simple(self):
        """Test merging simple dictionaries."""
        base = {"a": 1, "b": 2}
        updates = {"b": 3, "c": 4}
        result = merge_dicts(base, updates)
        assert result == {"a": 1, "b": 3, "c": 4}

    def test_merge_dicts_nested(self):
        """Test merging nested dictionaries."""
        base = {"a": {"x": 1, "y": 2}}
        updates = {"a": {"y": 3, "z": 4}}
        result = merge_dicts(base, updates)
        assert result == {"a": {"x": 1, "y": 3, "z": 4}}

    def test_merge_dicts_empty(self):
        """Test merging with empty dictionary."""
        base = {"a": 1}
        updates = {}
        result = merge_dicts(base, updates)
        assert result == {"a": 1}
