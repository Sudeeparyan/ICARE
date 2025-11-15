"""MCP client for simulator control."""

from __future__ import annotations

import os
from typing import Any, Dict, Optional

import httpx
import msgpack
from loguru import logger

from ..schemas import VehicleState
from .filesystem_client import CircuitBreaker


class SimClient:
    """MCP client for simulator control.

    Provides interface to simulation environment (CARLA/SUMO)
    for reset, step, and state snapshot operations.
    """

    def __init__(
        self,
        endpoint: str,
        token: Optional[str] = None,
        token_env: Optional[str] = None,
        max_retries: int = 3,
        retry_delay: float = 1.0,
    ):
        """Initialize simulator client.

        Args:
            endpoint: MCP server endpoint URL
            token: Auth token (if not provided, reads from token_env)
            token_env: Environment variable name for token
            max_retries: Maximum retry attempts
            retry_delay: Initial retry delay in seconds
        """
        self.endpoint = endpoint.rstrip("/")
        self.max_retries = max_retries
        self.retry_delay = retry_delay

        # Get token from env if not provided
        if token is None and token_env:
            token = os.getenv(token_env)

        self.token = token
        self._client = httpx.AsyncClient(
            timeout=httpx.Timeout(60.0),  # Longer timeout for sim ops
            headers={"Authorization": f"Bearer {token}"} if token else {},
        )

        self._circuit_breaker = CircuitBreaker()

    async def _call_jsonrpc(
        self,
        method: str,
        params: Optional[dict[str, Any]] = None,
    ) -> Any:
        """Call JSON-RPC method."""
        request_body = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": method,
            "params": params or {},
        }

        response = await self._client.post(
            f"{self.endpoint}/rpc",
            json=request_body,
        )
        response.raise_for_status()

        result = response.json()
        if "error" in result:
            raise ValueError(f"RPC error: {result['error']}")

        return result.get("result")

    async def reset(
        self,
        world_id: str = "default",
        seed: Optional[int] = None,
    ) -> dict[str, Any]:
        """Reset simulation environment.

        Args:
            world_id: World/scenario identifier
            seed: Random seed for deterministic simulation

        Returns:
            Initial state dict
        """
        params = {"world_id": world_id}
        if seed is not None:
            params["seed"] = seed

        result = await self._call_jsonrpc("sim.reset", params)
        logger.info(f"Simulation reset: world={world_id}, seed={seed}")
        return result

    async def step(
        self,
        actions: Dict[int, list[float]],
        delta_time: float = 0.1,
    ) -> dict[str, Any]:
        """Execute simulation step.

        Args:
            actions: Dict of {agent_id: [accel, steer]} actions
            delta_time: Simulation time step in seconds

        Returns:
            Observations dict with vehicle states
        """
        result = await self._call_jsonrpc(
            "sim.step",
            {
                "actions": actions,
                "delta_time": delta_time,
            },
        )
        return result

    async def snapshot(self) -> bytes:
        """Get current world state snapshot.

        Returns:
            MessagePack-encoded world state
        """
        result = await self._call_jsonrpc("sim.snapshot", {})

        # Result contains base64-encoded msgpack data
        import base64

        snapshot_bytes = base64.b64decode(result["data"])
        return snapshot_bytes

    def decode_snapshot(self, snapshot: bytes) -> dict[str, Any]:
        """Decode msgpack snapshot.

        Args:
            snapshot: MessagePack bytes

        Returns:
            Dict with world state
        """
        return msgpack.unpackb(snapshot, raw=False)

    async def get_vehicle_states(self) -> list[VehicleState]:
        """Get all vehicle states from current snapshot.

        Returns:
            List of VehicleState objects
        """
        snapshot_bytes = await self.snapshot()
        snapshot_dict = self.decode_snapshot(snapshot_bytes)

        vehicles = []
        for vehicle_data in snapshot_dict.get("vehicles", []):
            vehicles.append(VehicleState(**vehicle_data))

        return vehicles

    async def set_weather(self, weather_preset: str) -> None:
        """Set weather conditions (CARLA-specific).

        Args:
            weather_preset: Weather preset name
        """
        await self._call_jsonrpc("sim.set_weather", {"preset": weather_preset})

    async def get_metrics(self) -> dict[str, Any]:
        """Get simulation metrics.

        Returns:
            Dict with sim metrics (FPS, step time, etc.)
        """
        result = await self._call_jsonrpc("sim.metrics", {})
        return result

    async def close(self) -> None:
        """Close HTTP client."""
        await self._client.aclose()
