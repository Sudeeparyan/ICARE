"""Quality of Service monitoring for A2A bus."""

from __future__ import annotations

import time
from collections import deque
from dataclasses import dataclass, field
from typing import Deque, Dict, Optional

from ..schemas import QosMeta


@dataclass
class QosMetrics:
    """Aggregated QoS metrics for monitoring."""

    avg_rtt_ms: float = 0.0
    avg_loss_pct: float = 0.0
    avg_jitter_ms: float = 0.0
    max_rtt_ms: float = 0.0
    max_jitter_ms: float = 0.0
    sample_count: int = 0
    last_update_ms: int = 0


@dataclass
class QosEvent:
    """QoS threshold violation event."""

    event_type: str  # "high_loss", "high_jitter", "high_rtt"
    agent_id: int
    value: float
    threshold: float
    timestamp_ms: int


class QosMonitor:
    """Monitor and track Quality of Service metrics.

    Maintains rolling windows of QoS metrics per agent and detects
    threshold violations.
    """

    def __init__(
        self,
        window_size: int = 100,
        loss_threshold: float = 0.15,
        jitter_threshold_ms: float = 120.0,
        rtt_threshold_ms: float = 200.0,
    ):
        """Initialize QoS monitor.

        Args:
            window_size: Number of samples to keep in rolling window
            loss_threshold: Loss rate threshold for warnings (0.0-1.0)
            jitter_threshold_ms: Jitter threshold in milliseconds
            rtt_threshold_ms: RTT threshold in milliseconds
        """
        self.window_size = window_size
        self.loss_threshold = loss_threshold
        self.jitter_threshold_ms = jitter_threshold_ms
        self.rtt_threshold_ms = rtt_threshold_ms

        # Per-agent metrics windows
        self._rtt_windows: Dict[int, Deque[float]] = {}
        self._loss_windows: Dict[int, Deque[float]] = {}
        self._jitter_windows: Dict[int, Deque[float]] = {}

        # Aggregated metrics
        self._metrics: Dict[int, QosMetrics] = {}

        # Event buffer
        self._events: Deque[QosEvent] = deque(maxlen=1000)

    def update(self, agent_id: int, qos: QosMeta) -> Optional[QosEvent]:
        """Update QoS metrics for an agent.

        Args:
            agent_id: Agent identifier
            qos: QoS metadata from message

        Returns:
            QosEvent if threshold violated, None otherwise
        """
        # Initialize windows if needed
        if agent_id not in self._rtt_windows:
            self._rtt_windows[agent_id] = deque(maxlen=self.window_size)
            self._loss_windows[agent_id] = deque(maxlen=self.window_size)
            self._jitter_windows[agent_id] = deque(maxlen=self.window_size)
            self._metrics[agent_id] = QosMetrics()

        # Add samples to windows
        self._rtt_windows[agent_id].append(float(qos.rtt_ms))
        self._loss_windows[agent_id].append(float(qos.loss_pct) / 100.0)
        self._jitter_windows[agent_id].append(float(qos.jitter_ms))

        # Update aggregated metrics
        self._update_metrics(agent_id)

        # Check thresholds
        event = self._check_thresholds(agent_id)
        if event:
            self._events.append(event)

        return event

    def _update_metrics(self, agent_id: int) -> None:
        """Update aggregated metrics for an agent."""
        rtt_window = self._rtt_windows[agent_id]
        loss_window = self._loss_windows[agent_id]
        jitter_window = self._jitter_windows[agent_id]

        if not rtt_window:
            return

        metrics = self._metrics[agent_id]
        metrics.avg_rtt_ms = sum(rtt_window) / len(rtt_window)
        metrics.avg_loss_pct = sum(loss_window) / len(loss_window)
        metrics.avg_jitter_ms = sum(jitter_window) / len(jitter_window)
        metrics.max_rtt_ms = max(rtt_window)
        metrics.max_jitter_ms = max(jitter_window)
        metrics.sample_count = len(rtt_window)
        metrics.last_update_ms = int(time.time() * 1000)

    def _check_thresholds(self, agent_id: int) -> Optional[QosEvent]:
        """Check if any thresholds are violated.

        Returns:
            QosEvent if threshold violated, None otherwise
        """
        metrics = self._metrics[agent_id]
        timestamp_ms = int(time.time() * 1000)

        # Check loss rate
        if metrics.avg_loss_pct > self.loss_threshold:
            return QosEvent(
                event_type="high_loss",
                agent_id=agent_id,
                value=metrics.avg_loss_pct,
                threshold=self.loss_threshold,
                timestamp_ms=timestamp_ms,
            )

        # Check jitter
        if metrics.avg_jitter_ms > self.jitter_threshold_ms:
            return QosEvent(
                event_type="high_jitter",
                agent_id=agent_id,
                value=metrics.avg_jitter_ms,
                threshold=self.jitter_threshold_ms,
                timestamp_ms=timestamp_ms,
            )

        # Check RTT
        if metrics.avg_rtt_ms > self.rtt_threshold_ms:
            return QosEvent(
                event_type="high_rtt",
                agent_id=agent_id,
                value=metrics.avg_rtt_ms,
                threshold=self.rtt_threshold_ms,
                timestamp_ms=timestamp_ms,
            )

        return None

    def get_metrics(self, agent_id: int) -> Optional[QosMetrics]:
        """Get current metrics for an agent.

        Args:
            agent_id: Agent identifier

        Returns:
            QosMetrics if available, None otherwise
        """
        return self._metrics.get(agent_id)

    def get_all_metrics(self) -> Dict[int, QosMetrics]:
        """Get metrics for all agents."""
        return self._metrics.copy()

    def get_events(self, since_ms: Optional[int] = None) -> list[QosEvent]:
        """Get QoS events since timestamp.

        Args:
            since_ms: Unix timestamp in milliseconds (None = all events)

        Returns:
            List of QosEvent
        """
        if since_ms is None:
            return list(self._events)

        return [e for e in self._events if e.timestamp_ms >= since_ms]

    def clear(self) -> None:
        """Clear all metrics and events."""
        self._rtt_windows.clear()
        self._loss_windows.clear()
        self._jitter_windows.clear()
        self._metrics.clear()
        self._events.clear()
