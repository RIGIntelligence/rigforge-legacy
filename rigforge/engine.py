"""
RIGForge Governed Pipeline — full orchestration engine.

Splits tasks into governed slices, routes each through guardrail → sandbox → scorer,
and produces a ProofPacket with full trace.
"""

import yaml
from pathlib import Path
from typing import Dict, Any

from rigforge.guardrails import Guardrail
from rigforge.sandbox import Sandbox
from rigforge.observability import Tracer
from rigforge.scorer import DeviationScorer


class GovernedPipeline:
    """Execute a governed agent pipeline from a YAML definition."""

    def __init__(self, pipeline_path: str):
        self.path = Path(pipeline_path)
        self.config = yaml.safe_load(self.path.read_text())
        self.guardrail = Guardrail()
        self.sandbox = Sandbox()
        self.tracer = Tracer()
        self.scorer = DeviationScorer()

    def execute(self) -> Dict[str, Any]:
        """Execute the pipeline and return a ProofPacket."""
        run_id = self.tracer.start_run(self.config.get("name", "unnamed-pipeline"))

        slices = self.config.get("slices", [])
        results = []

        for i, slice_config in enumerate(slices):
            slice_name = slice_config.get("name", f"slice_{i}")
            content = slice_config.get("content", "")

            # If content is a file reference, read it
            if content.startswith("@"):
                file_path = self.path.parent / content[1:]
                content = file_path.read_text()

            self.tracer.log_event(run_id, f"slice_{i+1}_start", {"name": slice_name})

            # Gate 1: Guardrail
            violations = self.guardrail.scan(content)
            self.tracer.log_event(run_id, f"slice_{i+1}_guardrail", {
                "violations": len(violations),
                "critical": self.guardrail.critical_count(content),
            })

            # Gate 2: Sandbox
            sandbox_result = self.sandbox.simulate(content)
            self.tracer.log_event(run_id, f"slice_{i+1}_sandbox", {
                "hallucinations": sandbox_result["hallucination_count"],
            })

            # Gate 3: Score
            scores = self.scorer.score(content)
            self.tracer.log_event(run_id, f"slice_{i+1}_score", scores)

            slice_verdict = "CLEAR"
            if violations or sandbox_result["hallucination_detected"]:
                slice_verdict = "BLOCKED"
            elif scores["composite"] < 70:
                slice_verdict = "REVISE"

            results.append({
                "slice": slice_name,
                "guardrail_violations": len(violations),
                "hallucinations": sandbox_result["hallucination_count"],
                "score": scores["composite"],
                "verdict": slice_verdict,
            })

            self.tracer.log_event(run_id, f"slice_{i+1}_verdict", {"verdict": slice_verdict})

        # Overall verdict
        blocked = any(r["verdict"] == "BLOCKED" for r in results)
        overall_verdict = "BLOCKED" if blocked else "CLEAR"

        trace = self.tracer.end_run(run_id, overall_verdict)

        return {
            "pipeline": self.config.get("name", "unnamed"),
            "run_id": run_id,
            "slices_executed": len(results),
            "slice_results": results,
            "verdict": overall_verdict,
            "trace_event_count": trace["event_count"],
            "proofpacket_version": "1.0.0",
        }
