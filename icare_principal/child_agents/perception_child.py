"""
Perception Child Agent - Sensor Fusion and Object Detection

Responsibilities:
- Fuse data from multiple sensors (camera, lidar, radar)
- Detect and classify objects (vehicles, pedestrians, obstacles)
- Track detected objects over time
- Report perception results to parent agent

Uses MCP sim_client for sensor data from simulator.
"""

import asyncio
import time
from typing import Optional

from loguru import logger

from ..libs.a2a import InProcessA2ABus
from ..libs.schemas import QosMeta
from ..schemas import (
    AgentLevel,
    TaskType,
    ParentTaskAssignment,
    ChildTaskResult,
    HierarchicalIntent,
)


class PerceptionChildAgent:
    """Child agent for sensor fusion and perception."""

    def __init__(
        self,
        agent_id: int,
        a2a_bus: InProcessA2ABus,
        parent_id: Optional[int] = None,
    ):
        """
        Initialize perception child agent.

        Args:
            agent_id: Unique agent ID (e.g., 1004)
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

        # Sequence number
        self.seq = 0
        self.running = False

        logger.info(f"PerceptionChildAgent {agent_id} initialized")

    async def start(self):
        """Start the agent and subscribe to A2A topics."""
        self.running = True
        await self.a2a_bus.subscribe(
            topic="task_assignments",
            callback=self._handle_task_assignment,
            agent_id=self.agent_id,
        )
        logger.info(f"PerceptionChildAgent {self.agent_id} started")

    async def stop(self):
        """Stop the agent."""
        self.running = False
        logger.info(f"PerceptionChildAgent {self.agent_id} stopped")

    async def _handle_task_assignment(self, intent: HierarchicalIntent):
        """Handle task assignment from parent."""
        try:
            task = ParentTaskAssignment.model_validate_json(
                intent.payload.decode("utf-8")
            )

            if task.target_child_id and task.target_child_id != self.agent_id:
                return

            if task.task_type != TaskType.PERCEPTION:
                return

            logger.info(
                f"PerceptionChild {self.agent_id}: Received task {task.task_id}"
            )

            if not self.parent_id:
                self.parent_id = intent.sender_id

            self.active_tasks[task.task_id] = task
            await self._execute_perception_task(task)

        except Exception as e:
            logger.error(f"PerceptionChild {self.agent_id}: Error handling task: {e}")

    async def _execute_perception_task(self, task: ParentTaskAssignment):
        """Execute a perception task."""
        start_time = time.time()
        success = True
        error_message = None
        result_data = {}

        try:
            # Extract parameters
            sensors = task.input_data.get("sensors", ["camera", "lidar", "radar"])
            detection_range_m = task.input_data.get("detection_range_m", 100.0)

            logger.info(
                f"PerceptionChild {self.agent_id}: Processing sensors={sensors} "
                f"range={detection_range_m}m"
            )

            # Simulate perception processing
            await asyncio.sleep(0.5)  # Processing time

            # Generate mock detected objects
            detected_objects = [
                {
                    "id": 1,
                    "type": "vehicle",
                    "x": 25.0,
                    "y": -3.5,
                    "width": 1.8,
                    "length": 4.5,
                    "confidence": 0.95,
                },
                {
                    "id": 2,
                    "type": "pedestrian",
                    "x": 15.0,
                    "y": 10.0,
                    "width": 0.5,
                    "length": 0.5,
                    "confidence": 0.88,
                },
                {
                    "id": 3,
                    "type": "vehicle",
                    "x": -10.0,
                    "y": 3.5,
                    "width": 1.8,
                    "length": 4.5,
                    "confidence": 0.92,
                },
            ]

            result_data = {
                "detected_objects": detected_objects,
                "sensors_used": sensors,
                "detection_range_m": detection_range_m,
                "objects_detected": len(detected_objects),
            }

            logger.info(
                f"PerceptionChild {self.agent_id}: Detected {len(detected_objects)} objects"
            )

        except Exception as e:
            success = False
            error_message = str(e)
            logger.error(f"PerceptionChild {self.agent_id}: Task failed: {e}")

        finally:
            if task.task_id in self.active_tasks:
                del self.active_tasks[task.task_id]

            if success:
                self.completed_tasks += 1
            else:
                self.failed_tasks += 1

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
            return

        result = ChildTaskResult(
            task_id=task_id,
            child_id=self.agent_id,
            task_type=TaskType.PERCEPTION,
            success=success,
            result_data=result_data,
            error_message=error_message,
            execution_time_ms=execution_time_ms,
            timestamp_ms=int(time.time() * 1000),
        )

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

        await self.a2a_bus.publish(topic="child_results", intent=intent)

        logger.info(f"PerceptionChild {self.agent_id}: Sent result for task {task_id}")

    def get_stats(self) -> dict:
        """Get agent statistics."""
        return {
            "agent_id": self.agent_id,
            "agent_type": "perception_child",
            "parent_id": self.parent_id,
            "active_tasks": len(self.active_tasks),
            "completed_tasks": self.completed_tasks,
            "failed_tasks": self.failed_tasks,
            "running": self.running,
        }
