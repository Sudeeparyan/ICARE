"""
Control Child Agent - Low-Level Vehicle Control

Responsibilities:
- Execute trajectory tracking
- Generate throttle, brake, steering commands
- Ensure smooth and stable control
- Report control actions to parent agent

Uses MCP sim_client for sending control commands to simulator.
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


class ControlChildAgent:
    """Child agent for low-level vehicle control."""

    def __init__(
        self,
        agent_id: int,
        a2a_bus: InProcessA2ABus,
        parent_id: Optional[int] = None,
    ):
        """
        Initialize control child agent.

        Args:
            agent_id: Unique agent ID (e.g., 1003)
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

        logger.info(f"ControlChildAgent {agent_id} initialized")

    async def start(self):
        """Start the agent and subscribe to A2A topics."""
        self.running = True
        await self.a2a_bus.subscribe(
            topic="task_assignments",
            callback=self._handle_task_assignment,
            agent_id=self.agent_id,
        )
        logger.info(f"ControlChildAgent {self.agent_id} started")

    async def stop(self):
        """Stop the agent."""
        self.running = False
        logger.info(f"ControlChildAgent {self.agent_id} stopped")

    async def _handle_task_assignment(self, intent: HierarchicalIntent):
        """Handle task assignment from parent."""
        try:
            task = ParentTaskAssignment.model_validate_json(
                intent.payload.decode("utf-8")
            )

            if task.target_child_id and task.target_child_id != self.agent_id:
                return

            if task.task_type != TaskType.CONTROL:
                return

            logger.info(f"ControlChild {self.agent_id}: Received task {task.task_id}")

            if not self.parent_id:
                self.parent_id = intent.sender_id

            self.active_tasks[task.task_id] = task
            await self._execute_control_task(task)

        except Exception as e:
            logger.error(f"ControlChild {self.agent_id}: Error handling task: {e}")

    async def _execute_control_task(self, task: ParentTaskAssignment):
        """Execute a control task."""
        start_time = time.time()
        success = True
        error_message = None
        result_data = {}

        try:
            # Extract parameters
            mode = task.input_data.get("mode", "execute_trajectory")
            target_accel = task.input_data.get("target_accel", 0.0)
            target_steer = task.input_data.get("target_steer", 0.0)

            logger.info(
                f"ControlChild {self.agent_id}: Executing control mode='{mode}'"
            )

            # Simulate control execution
            await asyncio.sleep(0.2)  # Processing time

            # Generate mock control actions
            actions = []
            for i in range(10):  # 10 control steps
                actions.append(
                    {
                        "step": i,
                        "throttle": max(0, target_accel),
                        "brake": max(0, -target_accel),
                        "steering": target_steer,
                        "timestamp_ms": int((time.time() + i * 0.1) * 1000),
                    }
                )

            result_data = {
                "mode": mode,
                "actions": actions,
                "control_steps": len(actions),
                "avg_throttle": sum(a["throttle"] for a in actions) / len(actions),
                "avg_steering": sum(a["steering"] for a in actions) / len(actions),
            }

            logger.info(
                f"ControlChild {self.agent_id}: Executed {len(actions)} control steps"
            )

        except Exception as e:
            success = False
            error_message = str(e)
            logger.error(f"ControlChild {self.agent_id}: Task failed: {e}")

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
            task_type=TaskType.CONTROL,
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

        logger.info(f"ControlChild {self.agent_id}: Sent result for task {task_id}")

    def get_stats(self) -> dict:
        """Get agent statistics."""
        return {
            "agent_id": self.agent_id,
            "agent_type": "control_child",
            "parent_id": self.parent_id,
            "active_tasks": len(self.active_tasks),
            "completed_tasks": self.completed_tasks,
            "failed_tasks": self.failed_tasks,
            "running": self.running,
        }
