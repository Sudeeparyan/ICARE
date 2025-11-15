"""
Tracking Child Agent - Vehicle State Estimation

Responsibilities:
- Track nearby vehicles (neighbors)
- Estimate vehicle states (position, velocity, acceleration)
- Maintain situational awareness
- Report tracking data to parent agent

Uses MCP sim_client for real-time vehicle data from simulator.
"""

import asyncio
import time
from typing import Optional

from loguru import logger

from ..libs.a2a import InProcessA2ABus
from ..libs.schemas import VehicleState, NeighborTrack, QosMeta
from ..schemas import (
    AgentLevel,
    TaskType,
    ParentTaskAssignment,
    ChildTaskResult,
    HierarchicalIntent,
)


class TrackingChildAgent:
    """Child agent for vehicle tracking and state estimation."""

    def __init__(
        self,
        agent_id: int,
        a2a_bus: InProcessA2ABus,
        parent_id: Optional[int] = None,
    ):
        """
        Initialize tracking child agent.

        Args:
            agent_id: Unique agent ID (e.g., 1001)
            a2a_bus: Shared A2A bus for communication
            parent_id: Parent agent ID (optional)
        """
        self.agent_id = agent_id
        self.a2a_bus = a2a_bus
        self.parent_id = parent_id

        # Task tracking
        self.active_tasks: dict[int, ParentTaskAssignment] = {}
        self.completed_tasks: int = 0
        self.failed_tasks: int = 0

        # Sequence number for messages
        self.seq = 0

        # Running state
        self.running = False

        logger.info(f"TrackingChildAgent {agent_id} initialized")

    async def start(self):
        """Start the agent and subscribe to A2A topics."""
        self.running = True

        # Subscribe to task assignments
        await self.a2a_bus.subscribe(
            topic="task_assignments",
            callback=self._handle_task_assignment,
            agent_id=self.agent_id,
        )

        logger.info(f"TrackingChildAgent {self.agent_id} started")

    async def stop(self):
        """Stop the agent."""
        self.running = False
        logger.info(f"TrackingChildAgent {self.agent_id} stopped")

    async def _handle_task_assignment(self, intent: HierarchicalIntent):
        """Handle task assignment from parent."""
        try:
            # Decode task assignment
            task = ParentTaskAssignment.model_validate_json(
                intent.payload.decode("utf-8")
            )

            # Check if this task is for us
            if task.target_child_id and task.target_child_id != self.agent_id:
                return

            # Check if this is a tracking task
            if task.task_type != TaskType.TRACKING:
                return

            logger.info(
                f"TrackingChild {self.agent_id}: Received task {task.task_id} "
                f"from parent {intent.sender_id}"
            )

            # Store parent ID
            if not self.parent_id:
                self.parent_id = intent.sender_id

            # Execute task
            self.active_tasks[task.task_id] = task
            await self._execute_tracking_task(task)

        except Exception as e:
            logger.error(f"TrackingChild {self.agent_id}: Error handling task: {e}")

    async def _execute_tracking_task(self, task: ParentTaskAssignment):
        """Execute a tracking task."""
        start_time = time.time()
        success = True
        error_message = None
        result_data = {}

        try:
            # Extract parameters
            radius_m = task.input_data.get("radius_m", 100.0)
            ego_x = task.input_data.get("ego_x", 0.0)
            ego_y = task.input_data.get("ego_y", 0.0)

            logger.info(
                f"TrackingChild {self.agent_id}: Tracking vehicles within {radius_m}m "
                f"of ego at ({ego_x}, {ego_y})"
            )

            # Simulate tracking (in real system, would use MCP sim_client)
            await asyncio.sleep(0.3)  # Simulate processing time

            # Generate mock neighbor tracks
            neighbors = [
                {
                    "id": 2,
                    "x": ego_x + 10.0,
                    "y": ego_y - 3.5,
                    "heading": 0.0,
                    "speed": 25.0,
                    "ax": 0.0,
                    "ay": 0.0,
                },
                {
                    "id": 3,
                    "x": ego_x - 15.0,
                    "y": ego_y + 3.5,
                    "heading": 0.0,
                    "speed": 28.0,
                    "ax": 0.0,
                    "ay": 0.0,
                },
            ]

            result_data = {
                "neighbors": neighbors,
                "ego_position": {"x": ego_x, "y": ego_y},
                "tracking_radius_m": radius_m,
                "vehicles_tracked": len(neighbors),
            }

            logger.info(
                f"TrackingChild {self.agent_id}: Tracked {len(neighbors)} vehicles"
            )

        except Exception as e:
            success = False
            error_message = str(e)
            logger.error(f"TrackingChild {self.agent_id}: Task failed: {e}")

        finally:
            # Clean up
            if task.task_id in self.active_tasks:
                del self.active_tasks[task.task_id]

            # Update stats
            if success:
                self.completed_tasks += 1
            else:
                self.failed_tasks += 1

            # Send result back to parent
            execution_time_ms = (time.time() - start_time) * 1000
            await self._send_task_result(
                task.task_id,
                success,
                result_data,
                error_message,
                execution_time_ms,
            )

    async def _send_task_result(
        self,
        task_id: int,
        success: bool,
        result_data: dict,
        error_message: Optional[str],
        execution_time_ms: float,
    ):
        """Send task result to parent."""
        if not self.parent_id:
            logger.warning("TrackingChild: No parent ID set, cannot send result")
            return

        result = ChildTaskResult(
            task_id=task_id,
            child_id=self.agent_id,
            task_type=TaskType.TRACKING,
            success=success,
            result_data=result_data,
            error_message=error_message,
            execution_time_ms=execution_time_ms,
            timestamp_ms=int(time.time() * 1000),
        )

        # Create intent
        self.seq += 1
        intent = HierarchicalIntent(
            sender_id=self.agent_id,
            sender_level=AgentLevel.CHILD,
            target_id=self.parent_id,
            target_level=AgentLevel.PARENT,
            message_type="child_task_result",
            payload=result.model_dump_json().encode("utf-8"),
            seq=self.seq,
            ts_unix_ms=int(time.time() * 1000),
            qos=QosMeta(rtt_ms=0, loss_pct=0, jitter_ms=0),
        )

        # Publish via A2A bus
        await self.a2a_bus.publish(topic="child_results", intent=intent)

        logger.info(
            f"TrackingChild {self.agent_id}: Sent result for task {task_id} "
            f"(success={success}, exec_time={execution_time_ms:.1f}ms)"
        )

    def get_stats(self) -> dict:
        """Get agent statistics."""
        return {
            "agent_id": self.agent_id,
            "agent_type": "tracking_child",
            "parent_id": self.parent_id,
            "active_tasks": len(self.active_tasks),
            "completed_tasks": self.completed_tasks,
            "failed_tasks": self.failed_tasks,
            "running": self.running,
        }
