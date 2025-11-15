"""Test configuration and fixtures."""

import pytest
import asyncio
from typing import Generator


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Create an event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def mock_a2a_bus():
    """Mock A2A bus for testing."""
    from icare_principal.libs.a2a import InProcessA2ABus

    return InProcessA2ABus()


@pytest.fixture
def sample_vehicle_state():
    """Sample vehicle state for testing."""
    return {
        "x": 100.0,
        "y": 50.0,
        "heading": 0.0,
        "velocity": 25.0,
        "lane_id": 1,
    }


@pytest.fixture
def sample_neighbors():
    """Sample neighbor vehicles for testing."""
    return [
        {
            "id": 101,
            "x": 110.0,
            "y": 50.0,
            "heading": 0.0,
            "velocity": 25.0,
            "distance": 10.0,
        },
        {
            "id": 102,
            "x": 90.0,
            "y": 50.0,
            "heading": 0.0,
            "velocity": 20.0,
            "distance": 10.0,
        },
    ]
