"""Scheduled greetings using cron-like syntax."""

import json
import time
import threading
from datetime import datetime, timedelta
from pathlib import Path
from typing import Callable, Dict, List, Optional
from dataclasses import dataclass, field
from .greeter import Greeter
from .database import Database


@dataclass
class ScheduledJob:
    """A scheduled greeting job."""
    id: str
    name: str
    language: str
    schedule: str  # Simple format: "HH:MM" or "daily HH:MM" or "hourly"
    enabled: bool = True
    use_time: bool = True
    last_run: Optional[str] = None
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "language": self.language,
            "schedule": self.schedule,
            "enabled": self.enabled,
            "use_time": self.use_time,
            "last_run": self.last_run,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "ScheduledJob":
        return cls(**data)


class SimpleScheduler:
    """Simple scheduler for greeting jobs."""
    
    def __init__(self, jobs_file: str = "scheduled_jobs.json"):
        self.jobs_file = Path(jobs_file)
        self.jobs: Dict[str, ScheduledJob] = {}
        self.db = Database()
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._callbacks: Dict[str, Callable] = {}
        self._load_jobs()
    
    def _load_jobs(self):
        """Load jobs from file."""
        if self.jobs_file.exists():
            try:
                data = json.loads(self.jobs_file.read_text())
                for job_data in data.get("jobs", []):
                    job = ScheduledJob.from_dict(job_data)
                    self.jobs[job.id] = job
            except Exception:
                pass
    
    def _save_jobs(self):
        """Save jobs to file."""
        data = {"jobs": [job.to_dict() for job in self.jobs.values()]}
        self.jobs_file.write_text(json.dumps(data, indent=2))
    
    def add_job(
        self,
        id: str,
        name: str,
        schedule: str,
        language: str = "en",
        use_time: bool = True,
    ) -> ScheduledJob:
        """
        Add a scheduled greeting job.
        
        Schedule formats:
            "HH:MM" - Daily at specific time (e.g., "09:00")
            "hourly" - Every hour
            "every N minutes" - Every N minutes (e.g., "every 30 minutes")
        """
        job = ScheduledJob(
            id=id,
            name=name,
            language=language,
            schedule=schedule,
            use_time=use_time,
        )
        self.jobs[id] = job
        self._save_jobs()
        return job
    
    def remove_job(self, id: str) -> bool:
        """Remove a job."""
        if id in self.jobs:
            del self.jobs[id]
            self._save_jobs()
            return True
        return False
    
    def list_jobs(self) -> List[dict]:
        """List all jobs."""
        return [job.to_dict() for job in self.jobs.values()]
    
    def register_callback(self, name: str, callback: Callable):
        """Register a callback for when greetings are generated."""
        self._callbacks[name] = callback
    
    def _should_run(self, job: ScheduledJob, now: datetime) -> bool:
        """Check if a job should run now."""
        schedule = job.schedule.lower()
        
        # Check if already run this minute
        current_minute = now.strftime("%Y-%m-%d %H:%M")
        if job.last_run == current_minute:
            return False
        
        if schedule == "hourly":
            return now.minute == 0
        
        if schedule.startswith("every ") and "minute" in schedule:
            # Parse "every N minutes"
            try:
                minutes = int(schedule.split()[1])
                return now.minute % minutes == 0
            except (ValueError, IndexError):
                return False
        
        # Daily at HH:MM
        try:
            hour, minute = map(int, schedule.replace("daily ", "").split(":"))
            return now.hour == hour and now.minute == minute
        except ValueError:
            return False
    
    def _execute_job(self, job: ScheduledJob):
        """Execute a job."""
        greeter = Greeter(job.name, language=job.language)
        greeting = greeter.greet(use_time=job.use_time)
        
        # Save to database
        self.db.save_greeting(job.name, job.language, greeting, job.use_time)
        
        # Update last run
        job.last_run = datetime.now().strftime("%Y-%m-%d %H:%M")
        self._save_jobs()
        
        # Execute callbacks
        for callback in self._callbacks.values():
            try:
                callback(greeting, job)
            except Exception as e:
                print(f"Callback error: {e}")
        
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {greeting}")
    
    def _run_loop(self):
        """Main scheduler loop."""
        print("[Scheduler] Started")
        while self._running:
            now = datetime.now()
            
            for job in self.jobs.values():
                if job.enabled and self._should_run(job, now):
                    try:
                        self._execute_job(job)
                    except Exception as e:
                        print(f"[Scheduler] Job '{job.id}' failed: {e}")
            
            # Sleep until next minute
            sleep_time = 60 - now.second
            time.sleep(sleep_time)
    
    def start(self):
        """Start the scheduler in background."""
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()
    
    def stop(self):
        """Stop the scheduler."""
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)
        print("[Scheduler] Stopped")
    
    def run_once(self):
        """Run all enabled jobs once (for testing)."""
        for job in self.jobs.values():
            if job.enabled:
                self._execute_job(job)


# Global scheduler instance
_scheduler: Optional[SimpleScheduler] = None


def get_scheduler() -> SimpleScheduler:
    """Get the global scheduler."""
    global _scheduler
    if _scheduler is None:
        _scheduler = SimpleScheduler()
    return _scheduler
