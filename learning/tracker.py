import json
import os
import time
from datetime import datetime, timedelta

DATA_FILE = os.path.join(os.path.dirname(__file__), "..", "storage", "learning_data.json")

DEFAULT_DATA = {
    "total_sessions": 0,
    "total_runs": 0,
    "total_errors": 0,
    "error_types": {},
    "last_error_time": None,
    "error_fix_times": [],
    "session_start": None,
    "events": []
}

def _load() -> dict:
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass
    return dict(DEFAULT_DATA)

def _save(data: dict):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

class LearningTracker:
    def __init__(self):
        self.data = _load()
        if "events" not in self.data:
            self.data["events"] = []
            
        self._session_run_start = None

        # Start new session
        self.data["total_sessions"] += 1
        ts = time.time()
        self.data["session_start"] = ts
        self.data["events"].append({"type": "session", "ts": ts})
        _save(self.data)

    def record_run(self):
        """Called every time the user clicks Run."""
        self.data["total_runs"] += 1
        self._session_run_start = time.time()
        self.data["events"].append({"type": "run", "ts": self._session_run_start})
        _save(self.data)

    def record_error(self, error_type: str):
        """Called when an error is detected in stderr."""
        self.data["total_errors"] += 1
        counts = self.data.setdefault("error_types", {})
        counts[error_type] = counts.get(error_type, 0) + 1
        ts = time.time()
        self.data["last_error_time"] = ts
        self.data["events"].append({"type": "error", "error_type": error_type, "ts": ts})
        _save(self.data)

    def record_fix(self):
        """
        Called when a run succeeds after a previous run had errors.
        Records approximate time-to-fix.
        """
        if self.data.get("last_error_time") and self._session_run_start:
            ts = time.time()
            fix_duration = round(ts - self.data["last_error_time"], 1)
            self.data.setdefault("error_fix_times", []).append(fix_duration)
            self.data["events"].append({"type": "fix", "duration": fix_duration, "ts": ts})
            self.data["last_error_time"] = None
            _save(self.data)

    def get_stats(self, time_range: str = "All Time") -> dict:
        """
        Returns a summary dict for the dashboard.
        time_range can be "Today", "This Week", "This Month", or "All Time".
        """
        if time_range == "All Time":
            error_types = self.data.get("error_types", {})
            most_common = max(error_types, key=error_types.get) if error_types else "None"
            fix_times = self.data.get("error_fix_times", [])
            avg_fix = round(sum(fix_times) / len(fix_times), 1) if fix_times else None

            return {
                "total_sessions": self.data.get("total_sessions", 0),
                "total_runs": self.data.get("total_runs", 0),
                "total_errors": self.data.get("total_errors", 0),
                "most_common_error": most_common,
                "error_types": error_types,
                "avg_fix_time_sec": avg_fix,
            }

        # Calculate cutoff timestamp based on the selected time range
        now = datetime.now()
        if time_range == "Today":
            cutoff_dt = now.replace(hour=0, minute=0, second=0, microsecond=0)
        elif time_range == "This Week":
            # Start of week (Monday)
            cutoff_dt = (now - timedelta(days=now.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
        elif time_range == "This Month":
            cutoff_dt = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        else:
            cutoff_dt = datetime.min

        cutoff = cutoff_dt.timestamp()

        # Filter events for the time range
        sessions = 0
        runs = 0
        errors = 0
        error_types = {}
        fix_times = []

        for ev in self.data.get("events", []):
            if ev.get("ts", 0) >= cutoff:
                etype = ev.get("type")
                if etype == "session":
                    sessions += 1
                elif etype == "run":
                    runs += 1
                elif etype == "error":
                    errors += 1
                    err_name = ev.get("error_type", "Unknown")
                    error_types[err_name] = error_types.get(err_name, 0) + 1
                elif etype == "fix":
                    fix_times.append(ev.get("duration", 0))

        most_common = max(error_types, key=error_types.get) if error_types else "None"
        avg_fix = round(sum(fix_times) / len(fix_times), 1) if fix_times else None

        return {
            "total_sessions": sessions,
            "total_runs": runs,
            "total_errors": errors,
            "most_common_error": most_common,
            "error_types": error_types,
            "avg_fix_time_sec": avg_fix,
        }
