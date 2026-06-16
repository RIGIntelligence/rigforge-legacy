"""
RIGForge Observability — OpenTelemetry-style traces through every governed slice.

Not a metrics page. Full decision traces. Click any decision and walk backward
through the orchestrator, the model call, the guardrail check, the sandbox
simulation, and the final ProofPacket.
"""

import time
import uuid
from typing import Dict, List, Any
from datetime import datetime, timezone


class Tracer:
    """In-process tracer that records every governed slice event."""

    def __init__(self):
        self._runs: Dict[str, Dict] = {}

    def start_run(self, name: str) -> str:
        """Start a new governed run. Returns run_id."""
        run_id = str(uuid.uuid4())[:8]
        self._runs[run_id] = {
            "run_id": run_id,
            "name": name,
            "started_at": datetime.now(timezone.utc).isoformat(),
            "events": [],
            "status": "running",
        }
        self._log(run_id, "pipeline_start", {"name": name})
        return run_id

    def log_event(self, run_id: str, event: str, data: Dict = None):
        """Log an event in a run."""
        self._log(run_id, event, data or {})

    def _log(self, run_id: str, event: str, data: Dict):
        if run_id not in self._runs:
            return
        self._runs[run_id]["events"].append({
            "step": len(self._runs[run_id]["events"]) + 1,
            "event": event,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "data": data,
        })

    def end_run(self, run_id: str, verdict: str = None) -> Dict:
        """End a run and return the full trace."""
        if run_id not in self._runs:
            return {}
        run = self._runs[run_id]
        run["status"] = "completed"
        run["ended_at"] = datetime.now(timezone.utc).isoformat()
        if verdict:
            run["verdict"] = verdict
        self._log(run_id, "pipeline_end", {"verdict": verdict or "unknown"})
        run["event_count"] = len(run["events"])
        return run

    def get_trace(self, run_id: str) -> Dict:
        """Retrieve a completed trace by run_id."""
        return self._runs.get(run_id, {})

    def list_runs(self) -> List[str]:
        """List all run IDs."""
        return list(self._runs.keys())
