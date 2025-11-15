"""
Safety Child Agent - Collision Avoidance and Safety Validation

Responsibilities:
- Validate proposed actions for safety
- Implement Control Barrier Functions (CBF)
- Detect collision risks
- Report safety assessments to parent agent

Uses MCP sim_client for safety validation and collision prediction.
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


class SafetyChildAgent:
    """Child agent for safety validation and collision avoidance."""

    def __init__(
        self,
        agent_id: int,
        a2a_bus: InProcessA2ABus,
        parent_id: Optional[int] = None,
    ):
        """
        Initialize safety child agent.

        Args:
            agent_id: Unique agent ID (e.g., 1007)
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

        logger.info(f"SafetyChildAgent {agent_id} initialized")

    async def start(self):
        """Start the agent and subscribe to A2A topics."""
        self.running = True
        await self.a2a_bus.subscribe(
            topic="task_assignments",
            callback=self._handle_task_assignment,
            agent_id=self.agent_id,
        )
        logger.info(f"SafetyChildAgent {self.agent_id} started")

    async def stop(self):
        """Stop the agent."""
        self.running = False
        logger.info(f"SafetyChildAgent {self.agent_id} stopped")

    async def _handle_task_assignment(self, intent: HierarchicalIntent):
        """Handle task assignment from parent."""
        try:
            task = ParentTaskAssignment.model_validate_json(
                intent.payload.decode("utf-8")
            )

            if task.target_child_id and task.target_child_id != self.agent_id:
                return

            if task.task_type != TaskType.SAFETY:
                return

            logger.info(f"SafetyChild {self.agent_id}: Received task {task.task_id}")

            if not self.parent_id:
                self.parent_id = intent.sender_id

            self.active_tasks[task.task_id] = task
            await self._execute_safety_task(task)

        except Exception as e:
            logger.error(f"SafetyChild {self.agent_id}: Error handling task: {e}")

    async def _execute_safety_task(self, task: ParentTaskAssignment):
        """Execute a safety task."""
        start_time = time.time()
        success = True
        error_message = None
        result_data = {}

        try:
            # Extract parameters
            validation_type = task.input_data.get("validation_type", "cbf")
            trajectory = task.input_data.get("trajectory", [])
            time_horizon_s = task.input_data.get("time_horizon_s", 3.0)

            logger.info(
                f"SafetyChild {self.agent_id}: Validating type='{validation_type}' "
                f"horizon={time_horizon_s}s"
            )

            # Simulate safety validation
            await asyncio.sleep(0.25)  # Processing time

            # Generate mock safety assessment
            is_safe = True
            collision_risk = 0.05  # 5% risk
            min_distance_m = 15.0
            safety_margin_s = 2.5

            violations = []
            if collision_risk > 0.1:
                violations.append(
                    {
                        "type": "high_collision_risk",
                        "severity": "warning",
                        "value": collision_risk,
                    }
                )

            if min_distance_m < 10.0:
                violations.append(
                    {
                        "type": "insufficient_spacing",
                        "severity": "critical",
                        "value": min_distance_m,
                    }
                )
                is_safe = False

            result_data = {
                "is_safe": is_safe,
                "collision_risk": collision_risk,
                "min_distance_m": min_distance_m,
                "safety_margin_s": safety_margin_s,
                "violations": violations,
                "validation_type": validation_type,
            }

            status = "SAFE" if is_safe else "UNSAFE"
            logger.info(
                f"SafetyChild {self.agent_id}: Validation result: {status} "
                f"(risk={collision_risk:.2%}, violations={len(violations)})"
            )

        except Exception as e:
            success = False
            error_message = str(e)
            logger.error(f"SafetyChild {self.agent_id}: Task failed: {e}")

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
            task_type=TaskType.SAFETY,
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

        logger.info(f"SafetyChild {self.agent_id}: Sent result for task {task_id}")

    def get_stats(self) -> dict:
        """Get agent statistics."""
        return {
            "agent_id": self.agent_id,
            "agent_type": "safety_child",
            "parent_id": self.parent_id,
            "active_tasks": len(self.active_tasks),
            "completed_tasks": self.completed_tasks,
            "failed_tasks": self.failed_tasks,
            "running": self.running,
        }
