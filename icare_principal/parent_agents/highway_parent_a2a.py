"""
Enhanced Highway Parent Agent with A2A Bus Integration

Manages high-speed freeway scenarios with hierarchical communication.
"""

import asyncio
import time
from typing import Optional, Dict, Any, List, Set

from google.adk.agents import Agent
from loguru import logger

from icare_principal.libs.a2a import InProcessA2ABus
from icare_principal.libs.schemas import QosMeta
from icare_principal.schemas import (
    AgentLevel,
    ScenarioType,
    TaskType,
    CommandPriority,
    PrincipalCommand,
    ParentTaskAssignment,
    ChildTaskResult,
    ParentStatusReport,
    HierarchicalIntent,
)


class HighwayParentAgent:
    """Highway Parent Agent with A2A communication capabilities."""

    def __init__(
        self,
        agent_id: int = 100,
        model: str = "gemini-2.0-flash-exp",
        a2a_bus: Optional[InProcessA2ABus] = None,
    ):
        """Initialize Highway Parent Agent.

        Args:
            agent_id: Unique agent identifier
            model: Google ADK model name
            a2a_bus: A2A bus instance
        """
        self.agent_id = agent_id
        self.agent_level = AgentLevel.PARENT
        self.scenario_type = ScenarioType.HIGHWAY
        self.a2a_bus = a2a_bus if a2a_bus else InProcessA2ABus()

        # Google ADK agent for LLM reasoning
        self.adk_agent = Agent(
            name="highway_parent",
            model=model,
            description="Highway Parent Agent - High-speed freeway scenario coordinator",
            instruction="""
            You are the Highway Parent Agent for ICARE autonomous driving system.
            
            🛣️ YOUR SPECIALTY: Highway/Freeway Driving
            
            You excel at:
            • High-speed cruise control (80-120 km/h)
            • Safe lane changes at speed
            • Highway merging and on-ramp control
            • Platoon coordination
            • Adaptive cruise control with lead vehicle
            
            👥 YOUR CHILDREN (Task Specialists):
            
            1. **Tracking Child** (ID: 1001)
               - Estimates vehicle states and velocities
               - Tracks neighbors in 100m radius
               - Provides real-time position updates
            
            2. **Planning Child** (ID: 1002)
               - Plans lane change trajectories
               - Optimizes highway maneuvers
               - Generates smooth acceleration profiles
            
            3. **Control Child** (ID: 1003)
               - Executes low-level throttle/steering
               - Maintains cruise speed
               - Implements planned trajectories
            
            🎯 DECISION PROCESS:
            
            When you receive a PrincipalCommand for highway scenarios:
            
            1. **Assess Highway Conditions**
               - Current speed and lane
               - Traffic density
               - Available lanes for changes
               - Lead vehicle distance
            
            2. **Decompose into Tasks**
               Example for lane change:
               - Task 1: Track all vehicles (TRACKING)
               - Task 2: Plan safe trajectory (PLANNING)
               - Task 3: Execute control (CONTROL)
            
            3. **Assign Tasks via A2A**
               - Use high priority for time-critical maneuvers
               - Set dependencies (planning depends on tracking)
               - Monitor task results
            
            4. **Coordinate Execution**
               - Wait for tracking results before planning
               - Validate planning results before control
               - Handle failures gracefully
            
            5. **Report to Principal**
               - Send status reports every 2 seconds
               - Report task completions/failures
               - Update health status
            
            📊 PERFORMANCE TARGETS:
            - Task assignment latency: < 50ms
            - Lane change completion: < 5 seconds
            - Following distance: 2.0 seconds time gap
            - Max acceleration: ±3.0 m/s²
            
            Remember: You're the coordinator, not the executor. Delegate to children!
            """,
        )

        # State management
        self._running = False
        self._active = False
        self._active_children: Set[int] = set()
        self._pending_tasks: Dict[int, ParentTaskAssignment] = {}
        self._completed_tasks: List[ChildTaskResult] = []
        self._task_seq = 0

        # Statistics
        self._stats = {
            "commands_received": 0,
            "tasks_assigned": 0,
            "tasks_completed": 0,
            "tasks_failed": 0,
        }

        logger.info(
            f"Highway Parent Agent {agent_id} initialized",
            agent_id=agent_id,
            scenario="HIGHWAY",
        )

    async def start(self) -> None:
        """Start Highway Parent Agent."""
        self._running = True
        logger.info("Highway Parent starting...", agent_id=self.agent_id)

        # Subscribe to A2A topics
        await self.a2a_bus.subscribe(
            topic="principal_commands",
            callback=self._handle_principal_command,
            agent_id=self.agent_id,
        )

        await self.a2a_bus.subscribe(
            topic="child_results",
            callback=self._handle_child_result,
            agent_id=self.agent_id,
        )

        # Start status reporting loop
        asyncio.create_task(self._status_reporting_loop())

    async def stop(self) -> None:
        """Stop Highway Parent Agent."""
        self._running = False
        self._active = False
        logger.info("Highway Parent stopping...", agent_id=self.agent_id)

    async def _handle_principal_command(self, intent: HierarchicalIntent) -> None:
        """Handle command from Principal agent."""
        try:
            command = PrincipalCommand.model_validate_json(
                intent.payload.decode("utf-8")
            )

            # Check if this command is for us
            if command.target_parent_id and command.target_parent_id != self.agent_id:
                return

            if command.scenario_type != ScenarioType.HIGHWAY:
                return

            self._stats["commands_received"] += 1
            self._active = True

            logger.info(
                f"Highway Parent received command {command.command_id}",
                command_id=command.command_id,
                priority=command.priority.name,
                parameters=command.parameters,
            )

            # Execute highway scenario logic
            await self._execute_highway_scenario(command)

        except Exception as e:
            logger.error(f"Error handling principal command: {e}")

    async def _execute_highway_scenario(self, command: PrincipalCommand) -> None:
        """Execute highway-specific scenario logic."""
        logger.info(
            "Executing highway scenario",
            command_id=command.command_id,
            params=command.parameters,
        )

        # Example: Coordinate highway lane change
        # 1. Track surrounding vehicles
        tracking_task_id = await self.assign_task(
            task_type=TaskType.TRACKING,
            priority=CommandPriority.HIGH,
            target_child_id=1001,  # Tracking child
            input_data={
                "radius_m": 100,
                "update_rate_hz": 10,
                "focus": "highway_neighbors",
            },
        )

        # 2. Plan trajectory (depends on tracking)
        planning_task_id = await self.assign_task(
            task_type=TaskType.PLANNING,
            priority=CommandPriority.HIGH,
            target_child_id=1002,  # Planning child
            input_data={
                "maneuver": "lane_change",
                "target_lane": command.parameters.get("target_lane", 2),
                "target_speed": command.parameters.get("target_speed", 30.0),
                "comfort_priority": "high",
            },
            dependencies=[tracking_task_id],
        )

        # 3. Execute control (depends on planning)
        control_task_id = await self.assign_task(
            task_type=TaskType.CONTROL,
            priority=CommandPriority.HIGH,
            target_child_id=1003,  # Control child
            input_data={
                "mode": "highway_cruise",
                "smooth_factor": 0.8,
            },
            dependencies=[planning_task_id],
        )

        logger.info(
            f"Highway scenario tasks assigned: track={tracking_task_id}, "
            f"plan={planning_task_id}, control={control_task_id}"
        )

    async def assign_task(
        self,
        task_type: TaskType,
        priority: CommandPriority = CommandPriority.NORMAL,
        target_child_id: Optional[int] = None,
        input_data: Optional[Dict[str, Any]] = None,
        dependencies: Optional[List[int]] = None,
        timeout_ms: int = 3000,
    ) -> int:
        """Assign task to Child agent."""
        self._task_seq += 1
        task_id = self._task_seq

        assignment = ParentTaskAssignment(
            task_id=task_id,
            task_type=task_type,
            priority=priority,
            target_child_id=target_child_id,
            input_data=input_data or {},
            dependencies=dependencies or [],
            timeout_ms=timeout_ms,
            timestamp_ms=int(time.time() * 1000),
        )

        self._pending_tasks[task_id] = assignment
        self._stats["tasks_assigned"] += 1

        logger.debug(
            f"Highway Parent assigning task {task_id}: {task_type.name}",
            task_id=task_id,
            task_type=task_type.name,
            priority=priority.name,
            target_child=target_child_id,
        )

        # Serialize and publish via A2A bus
        payload = assignment.model_dump_json().encode("utf-8")
        intent = HierarchicalIntent(
            sender_id=self.agent_id,
            sender_level=AgentLevel.PARENT,
            target_id=target_child_id or 0,
            target_level=AgentLevel.CHILD,
            message_type="task_assignment",
            payload=payload,
            seq=self._task_seq,
            ts_unix_ms=int(time.time() * 1000),
            qos=QosMeta(rtt_ms=0, loss_pct=0, jitter_ms=0),
        )

        await self.a2a_bus.publish(topic="task_assignments", intent=intent)

        return task_id

    async def _handle_child_result(self, intent: HierarchicalIntent) -> None:
        """Handle result from Child agent."""
        try:
            result = ChildTaskResult.model_validate_json(intent.payload.decode("utf-8"))

            # Track active child
            if result.child_id not in self._active_children:
                self._active_children.add(result.child_id)

            # Update task status
            if result.task_id in self._pending_tasks:
                del self._pending_tasks[result.task_id]

            self._completed_tasks.append(result)

            if result.success:
                self._stats["tasks_completed"] += 1
                logger.info(
                    f"Highway task {result.task_id} completed by child {result.child_id}",
                    task_id=result.task_id,
                    child_id=result.child_id,
                    exec_time=result.execution_time_ms,
                    result=result.result_data,
                )
            else:
                self._stats["tasks_failed"] += 1
                logger.warning(
                    f"Highway task {result.task_id} failed: {result.error_message}",
                    task_id=result.task_id,
                    error=result.error_message,
                )

        except Exception as e:
            logger.error(f"Error handling child result: {e}")

    async def _status_reporting_loop(self) -> None:
        """Periodic status reporting to Principal."""
        while self._running:
            try:
                report = ParentStatusReport(
                    parent_id=self.agent_id,
                    scenario_type=ScenarioType.HIGHWAY,
                    active_children=list(self._active_children),
                    completed_tasks=self._stats["tasks_completed"],
                    failed_tasks=self._stats["tasks_failed"],
                    current_load=len(self._pending_tasks) / 10.0,
                    health_status="healthy" if self._active else "standby",
                    timestamp_ms=int(time.time() * 1000),
                )

                # Serialize and publish
                payload = report.model_dump_json().encode("utf-8")
                intent = HierarchicalIntent(
                    sender_id=self.agent_id,
                    sender_level=AgentLevel.PARENT,
                    target_id=0,  # Broadcast to Principal
                    target_level=AgentLevel.PRINCIPAL,
                    message_type="parent_status",
                    payload=payload,
                    seq=self._task_seq,
                    ts_unix_ms=int(time.time() * 1000),
                    qos=QosMeta(rtt_ms=0, loss_pct=0, jitter_ms=0),
                )

                await self.a2a_bus.publish(topic="parent_status", intent=intent)

                await asyncio.sleep(2.0)  # Report every 2 seconds

            except Exception as e:
                logger.error(f"Error in status reporting: {e}")
                await asyncio.sleep(2.0)

    def get_stats(self) -> Dict[str, Any]:
        """Get Highway Parent statistics."""
        return {
            "agent_id": self.agent_id,
            "scenario": "HIGHWAY",
            "active": self._active,
            "active_children": len(self._active_children),
            "pending_tasks": len(self._pending_tasks),
            **self._stats,
        }


# Export for backwards compatibility with existing tools
highway_parent = Agent(
    name="highway_parent",
    model="gemini-2.0-flash-exp",
    description="Highway Parent Agent - Manages high-speed freeway scenarios",
    instruction="You are the Highway Parent Agent. See HighwayParentAgent class for full A2A integration.",
)
