"""Tests for the metrics module."""

import pytest
from greeter.metrics import Counter, Gauge, Histogram, MetricsRegistry


class TestCounter:
    
    def test_increment(self):
        """Test counter increment."""
        counter = Counter(name="test_counter", help="Test")
        counter.inc()
        counter.inc(5)
        assert counter.get() == 6
    
    def test_labels(self):
        """Test counter with labels."""
        counter = Counter(name="test_counter", help="Test", labels=["method"])
        counter.inc(1, method="GET")
        counter.inc(2, method="POST")
        counter.inc(1, method="GET")
        
        assert counter.get(method="GET") == 2
        assert counter.get(method="POST") == 2


class TestGauge:
    
    def test_set(self):
        """Test gauge set."""
        gauge = Gauge(name="test_gauge", help="Test")
        gauge.set(42)
        assert gauge._value == 42
    
    def test_inc_dec(self):
        """Test gauge increment and decrement."""
        gauge = Gauge(name="test_gauge", help="Test")
        gauge.set(10)
        gauge.inc(5)
        gauge.dec(3)
        assert gauge._value == 12


class TestHistogram:
    
    def test_observe(self):
        """Test histogram observation."""
        hist = Histogram(name="test_histogram", help="Test")
        hist.observe(0.1)
        hist.observe(0.5)
        hist.observe(1.0)
        
        assert hist._count == 3
        assert hist._sum == 1.6
    
    def test_collect(self):
        """Test histogram collection."""
        hist = Histogram(name="test_histogram", help="Test", buckets=[0.1, 0.5, 1.0])
        hist.observe(0.05)
        hist.observe(0.3)
        hist.observe(0.7)
        
        output = hist.collect()
        assert any("le=\"0.1\"" in line and " 1" in line for line in output)
        assert any("le=\"0.5\"" in line and " 2" in line for line in output)


class TestMetricsRegistry:
    
    def test_registry(self):
        """Test metrics registry."""
        registry = MetricsRegistry()
        
        # Default metrics should exist
        assert registry.greetings_total is not None
        assert registry.request_duration is not None
    
    def test_collect(self):
        """Test collecting all metrics."""
        registry = MetricsRegistry()
        registry.greetings_total.inc(language="en", time_based="false")
        
        output = registry.collect()
        
        assert "greeter_uptime_seconds" in output
        assert "greeter_greetings_total" in output
