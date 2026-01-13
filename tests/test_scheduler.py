"""Tests for the scheduler module."""

import pytest
import tempfile
import os
from datetime import datetime
from greeter.scheduler import SimpleScheduler, ScheduledJob


@pytest.fixture
def scheduler():
    """Create a temporary scheduler."""
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        jobs_file = f.name
    
    sched = SimpleScheduler(jobs_file)
    yield sched
    
    sched.stop()
    try:
        os.unlink(jobs_file)
    except FileNotFoundError:
        pass


class TestScheduler:
    
    def test_add_job(self, scheduler):
        """Test adding a job."""
        job = scheduler.add_job(
            id="test-job",
            name="Alice",
            schedule="09:00",
            language="en",
        )
        
        assert job.id == "test-job"
        assert job.name == "Alice"
        assert job.schedule == "09:00"
        assert job.enabled is True
    
    def test_remove_job(self, scheduler):
        """Test removing a job."""
        scheduler.add_job(id="test", name="Bob", schedule="10:00")
        
        result = scheduler.remove_job("test")
        
        assert result is True
        assert "test" not in scheduler.jobs
    
    def test_list_jobs(self, scheduler):
        """Test listing jobs."""
        scheduler.add_job(id="job1", name="Alice", schedule="09:00")
        scheduler.add_job(id="job2", name="Bob", schedule="10:00")
        
        jobs = scheduler.list_jobs()
        
        assert len(jobs) == 2
    
    def test_job_persistence(self, scheduler):
        """Test that jobs are saved to file."""
        scheduler.add_job(id="persist", name="Test", schedule="hourly")
        
        # Create new scheduler with same file
        new_scheduler = SimpleScheduler(str(scheduler.jobs_file))
        
        assert "persist" in new_scheduler.jobs
    
    def test_should_run_hourly(self, scheduler):
        """Test hourly schedule detection."""
        job = ScheduledJob(
            id="hourly",
            name="Test",
            language="en",
            schedule="hourly",
        )
        
        # Create datetime at the top of an hour
        on_hour = datetime(2024, 1, 1, 9, 0, 0)
        off_hour = datetime(2024, 1, 1, 9, 30, 0)
        
        assert scheduler._should_run(job, on_hour) is True
        assert scheduler._should_run(job, off_hour) is False
    
    def test_should_run_daily(self, scheduler):
        """Test daily schedule detection."""
        job = ScheduledJob(
            id="daily",
            name="Test",
            language="en",
            schedule="09:00",
        )
        
        match_time = datetime(2024, 1, 1, 9, 0, 0)
        no_match = datetime(2024, 1, 1, 10, 0, 0)
        
        assert scheduler._should_run(job, match_time) is True
        assert scheduler._should_run(job, no_match) is False
    
    def test_run_once(self, scheduler):
        """Test running all jobs once."""
        scheduler.add_job(id="once", name="RunOnce", schedule="hourly")
        
        # This should execute without error
        scheduler.run_once()
        
        # Job should have a last_run timestamp
        assert scheduler.jobs["once"].last_run is not None
    
    def test_callback(self, scheduler):
        """Test callback registration."""
        results = []
        
        def my_callback(greeting, job):
            results.append(greeting)
        
        scheduler.register_callback("test", my_callback)
        scheduler.add_job(id="cb-test", name="Callback", schedule="hourly")
        scheduler.run_once()
        
        assert len(results) == 1
        assert "Callback" in results[0]
