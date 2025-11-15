"""In-process Agent-to-Agent message bus with QoS monitoring."""

from __future__ import annotations

import asyncio
import time
from collections import deque
from dataclasses import dataclass
from typing import Any, Callable, Deque, Dict, Optional, Set

from loguru import logger

from .qos import QosMonitor
from .schemas import Intent


@dataclass(frozen=True, eq=True)
class Subscription:
    """Subscription to A2A topic."""

    topic: str
    callback: Callable[[Intent], None]
    agent_id: int

    def __hash__(self) -> int:
        """Make Subscription hashable for use in sets."""
        return hash((self.topic, self.agent_id, id(self.callback)))


class A2ABusError(Exception):
    """Base exception for A2A bus errors."""

    pass


class BackpressureError(A2ABusError):
    """Raised when message buffer is full."""

    pass


class InProcessA2ABus:
    """In-process pub/sub bus for Agent-to-Agent communication.

    Features:
    - Async publish/subscribe
    - Ring buffer with backpressure handling
    - QoS monitoring per agent
    - Message ordering and deduplication
    """

    def __init__(
        self,
        buffer_size: int = 2048,
        max_subscribers: int = 10,
        enable_qos: bool = True,
    ):
        """Initialize A2A bus.

        Args:
            buffer_size: Maximum messages in buffer per topic
            max_subscribers: Maximum subscribers per topic
            enable_qos: Enable QoS monitoring
        """
        self.buffer_size = buffer_size
        self.max_subscribers = max_subscribers

        # Topic buffers (ring buffers)
        self._buffers: Dict[str, Deque[Intent]] = {}

        # Subscribers per topic
        self._subscribers: Dict[str, Set[Subscription]] = {}

        # Per-agent sequence tracking for deduplication
        self._last_seq: Dict[tuple[str, int], int] = {}

        # QoS monitoring
        self._qos_monitor: Optional[QosMonitor] = None
        if enable_qos:
            self._qos_monitor = QosMonitor()

        # Statistics
        self._stats = {
            "messages_published": 0,
            "messages_delivered": 0,
            "messages_dropped": 0,
            "backpressure_events": 0,
            "duplicate_messages": 0,
        }

        # Lock for thread-safe operations
        self._lock = asyncio.Lock()

    async def publish(
        self,
        topic: str,
        intent: Intent,
        check_backpressure: bool = True,
    ) -> None:
        """Publish intent message to topic.

        Args:
            topic: Topic name
            intent: Intent message to publish
            check_backpressure: Raise error if buffer full

        Raises:
            BackpressureError: If buffer full and check_backpressure=True
        """
        async with self._lock:
            # Initialize buffer if needed
            if topic not in self._buffers:
                self._buffers[topic] = deque(maxlen=self.buffer_size)
                self._subscribers[topic] = set()

            buffer = self._buffers[topic]

            # Check backpressure
            if len(buffer) >= self.buffer_size:
                self._stats["backpressure_events"] += 1
                if check_backpressure:
                    raise BackpressureError(
                        f"Buffer full for topic {topic}: {len(buffer)}/{self.buffer_size}"
                    )
                # Drop oldest message
                buffer.popleft()
                self._stats["messages_dropped"] += 1
                logger.warning(
                    f"Dropped oldest message from {topic} due to backpressure"
                )

            # Check for duplicate (same agent_id + seq)
            seq_key = (topic, intent.agent_id)
            last_seq = self._last_seq.get(seq_key, -1)

            if intent.seq <= last_seq:
                self._stats["duplicate_messages"] += 1
                logger.debug(
                    f"Duplicate message from agent {intent.agent_id}: "
                    f"seq={intent.seq}, last_seq={last_seq}"
                )
                return

            # Update sequence tracking
            self._last_seq[seq_key] = intent.seq

            # Add to buffer
            buffer.append(intent)
            self._stats["messages_published"] += 1

            # Update QoS metrics
            if self._qos_monitor:
                event = self._qos_monitor.update(intent.agent_id, intent.qos)
                if event:
                    logger.warning(
                        f"QoS threshold violated: {event.event_type} "
                        f"agent={event.agent_id} value={event.value:.2f} "
                        f"threshold={event.threshold:.2f}"
                    )

            # Deliver to subscribers asynchronously (outside lock to avoid deadlock)
            asyncio.create_task(self._deliver_to_subscribers(topic, intent))

    async def _deliver_to_subscribers(self, topic: str, intent: Intent) -> None:
        """Deliver message to all subscribers.

        Args:
            topic: Topic name
            intent: Intent message to deliver
        """
        # Get subscribers (make a copy to avoid issues if subscribers change)
        async with self._lock:
            subscribers = list(self._subscribers.get(topic, set()))

        for sub in subscribers:
            try:
                # Call subscriber callback
                if asyncio.iscoroutinefunction(sub.callback):
                    await sub.callback(intent)
                else:
                    sub.callback(intent)
                self._stats["messages_delivered"] += 1
            except Exception as e:
                logger.error(
                    f"Error delivering message to subscriber {sub.agent_id}: {e}"
                )

    async def subscribe(
        self,
        topic: str,
        callback: Callable[[Intent], None],
        agent_id: int,
    ) -> Subscription:
        """Subscribe to topic.

        Args:
            topic: Topic name
            callback: Function to call with received messages
            agent_id: Subscriber agent ID

        Returns:
            Subscription handle

        Raises:
            A2ABusError: If max subscribers reached
        """
        async with self._lock:
            # Initialize topic if needed
            if topic not in self._subscribers:
                self._subscribers[topic] = set()
                self._buffers[topic] = deque(maxlen=self.buffer_size)

            # Check subscriber limit
            if len(self._subscribers[topic]) >= self.max_subscribers:
                raise A2ABusError(
                    f"Max subscribers ({self.max_subscribers}) reached for topic {topic}"
                )

            # Create subscription
            sub = Subscription(topic=topic, callback=callback, agent_id=agent_id)
            self._subscribers[topic].add(sub)

            logger.info(f"Agent {agent_id} subscribed to topic {topic}")
            return sub

    async def unsubscribe(self, subscription: Subscription) -> None:
        """Unsubscribe from topic.

        Args:
            subscription: Subscription to remove
        """
        async with self._lock:
            topic = subscription.topic
            if topic in self._subscribers:
                self._subscribers[topic].discard(subscription)
                logger.info(
                    f"Agent {subscription.agent_id} unsubscribed from topic {topic}"
                )

    def get_stats(self) -> Dict[str, Any]:
        """Get bus statistics.

        Returns:
            Dictionary of statistics
        """
        return self._stats.copy()

    def get_qos_metrics(self, agent_id: Optional[int] = None) -> Any:
        """Get QoS metrics.

        Args:
            agent_id: Specific agent ID (None = all agents)

        Returns:
            QosMetrics or dict of metrics
        """
        if not self._qos_monitor:
            return None

        if agent_id is not None:
            return self._qos_monitor.get_metrics(agent_id)
        return self._qos_monitor.get_all_metrics()

    def get_qos_events(self, since_ms: Optional[int] = None) -> Any:
        """Get QoS events.

        Args:
            since_ms: Unix timestamp in milliseconds

        Returns:
            List of QosEvent
        """
        if not self._qos_monitor:
            return []
        return self._qos_monitor.get_events(since_ms)

    async def clear(self) -> None:
        """Clear all buffers and subscriptions."""
        async with self._lock:
            self._buffers.clear()
            self._subscribers.clear()
            self._last_seq.clear()
            self._stats = {
                "messages_published": 0,
                "messages_delivered": 0,
                "messages_dropped": 0,
                "backpressure_events": 0,
                "duplicate_messages": 0,
            }
            if self._qos_monitor:
                self._qos_monitor.clear()
