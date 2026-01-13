"""Prometheus metrics for Greeter."""

import time
from functools import wraps
from typing import Callable, Dict
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Counter:
    """Simple counter metric."""
    name: str
    help: str
    labels: list = field(default_factory=list)
    _values: Dict[tuple, float] = field(default_factory=dict)
    
    def inc(self, value: float = 1, **labels):
        key = tuple(sorted(labels.items()))
        self._values[key] = self._values.get(key, 0) + value
    
    def get(self, **labels) -> float:
        key = tuple(sorted(labels.items()))
        return self._values.get(key, 0)
    
    def collect(self) -> list:
        result = []
        for labels, value in self._values.items():
            label_str = ",".join(f'{k}="{v}"' for k, v in labels)
            if label_str:
                result.append(f"{self.name}{{{label_str}}} {value}")
            else:
                result.append(f"{self.name} {value}")
        return result


@dataclass
class Histogram:
    """Simple histogram metric."""
    name: str
    help: str
    buckets: list = field(default_factory=lambda: [0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10])
    _observations: list = field(default_factory=list)
    _sum: float = 0
    _count: int = 0
    
    def observe(self, value: float):
        self._observations.append(value)
        self._sum += value
        self._count += 1
    
    def collect(self) -> list:
        result = []
        for bucket in self.buckets:
            count = sum(1 for v in self._observations if v <= bucket)
            result.append(f'{self.name}_bucket{{le="{bucket}"}} {count}')
        result.append(f'{self.name}_bucket{{le="+Inf"}} {self._count}')
        result.append(f"{self.name}_sum {self._sum}")
        result.append(f"{self.name}_count {self._count}")
        return result


@dataclass  
class Gauge:
    """Simple gauge metric."""
    name: str
    help: str
    _value: float = 0
    
    def set(self, value: float):
        self._value = value
    
    def inc(self, value: float = 1):
        self._value += value
    
    def dec(self, value: float = 1):
        self._value -= value
    
    def collect(self) -> list:
        return [f"{self.name} {self._value}"]


class MetricsRegistry:
    """Registry for all metrics."""
    
    def __init__(self):
        self._metrics = {}
        self._start_time = datetime.now()
        
        # Default metrics
        self.greetings_total = Counter(
            name="greeter_greetings_total",
            help="Total number of greetings generated",
            labels=["language", "time_based"]
        )
        self.register(self.greetings_total)
        
        self.request_duration = Histogram(
            name="greeter_request_duration_seconds",
            help="Request duration in seconds"
        )
        self.register(self.request_duration)
        
        self.active_connections = Gauge(
            name="greeter_websocket_connections",
            help="Number of active WebSocket connections"
        )
        self.register(self.active_connections)
        
        self.errors_total = Counter(
            name="greeter_errors_total",
            help="Total number of errors",
            labels=["type"]
        )
        self.register(self.errors_total)
    
    def register(self, metric):
        """Register a metric."""
        self._metrics[metric.name] = metric
    
    def collect(self) -> str:
        """Collect all metrics in Prometheus format."""
        lines = []
        
        # Add uptime
        uptime = (datetime.now() - self._start_time).total_seconds()
        lines.append(f"# HELP greeter_uptime_seconds Time since service started")
        lines.append(f"# TYPE greeter_uptime_seconds gauge")
        lines.append(f"greeter_uptime_seconds {uptime}")
        lines.append("")
        
        for metric in self._metrics.values():
            lines.append(f"# HELP {metric.name} {metric.help}")
            if isinstance(metric, Counter):
                lines.append(f"# TYPE {metric.name} counter")
            elif isinstance(metric, Histogram):
                lines.append(f"# TYPE {metric.name} histogram")
            elif isinstance(metric, Gauge):
                lines.append(f"# TYPE {metric.name} gauge")
            lines.extend(metric.collect())
            lines.append("")
        
        return "\n".join(lines)


# Global registry
metrics = MetricsRegistry()


def track_time(metric_name: str = None):
    """Decorator to track function execution time."""
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start = time.time()
            try:
                result = func(*args, **kwargs)
                return result
            finally:
                duration = time.time() - start
                metrics.request_duration.observe(duration)
        
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            start = time.time()
            try:
                result = await func(*args, **kwargs)
                return result
            finally:
                duration = time.time() - start
                metrics.request_duration.observe(duration)
        
        if hasattr(func, '__wrapped__'):
            return async_wrapper
        return wrapper
    return decorator
