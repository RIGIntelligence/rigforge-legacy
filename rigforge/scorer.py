"""
RIGForge Deviation Scorer — measures output against the median baseline.

The median is the enemy. Deviation is the answer. Production is the proof.
"""

import re
from typing import Dict


class DeviationScorer:
    """Scores AI output against deviation engines."""

    def score(self, text: str) -> Dict:
        """Score text on 4 axes. Returns composite score."""

        # Anti-Median: how different from generic AI output (0-100)
        generic_markers = [
            "in today's", "it is important to", "in conclusion",
            "as we have seen", "furthermore", "moreover", "additionally",
            "it is worth noting", "in the rapidly evolving", "landscape",
            "in this article", "we will explore", "let's dive in",
            "whether you're", "by the end of this", "you'll have",
        ]
        generic_hits = sum(1 for m in generic_markers if m.lower() in text.lower())
        anti_median = max(0, 100 - (generic_hits * 12))

        # Mechanism: concrete technical detail (0-10)
        tech_terms = [
            "vLLM", "TensorRT", "KV-cache", "continuous batching",
            "OpenTelemetry", "guardrail", "sandbox", "digital twin",
            "prefix caching", "context window", "inference", "orchestrator",
            "ReAct", "MCP", "RAG", "vector DB", "FinOps", "DRAM",
            "GPU", "throughput", "latency", "token", "embedding",
        ]
        mechanism_hits = sum(1 for t in tech_terms if t.lower() in text.lower())
        mechanism = min(10, mechanism_hits)

        # Reality Anchor: verifiable claims with numbers (0-10)
        number_patterns = re.findall(r'\b\d+[%]?\b|\$\d+|\d+\s*(minutes?|hours?|days?|seconds?)', text)
        reality_anchor = min(10, len(number_patterns))

        # Memory Residue: what sticks after 48 hours (0-10)
        memorable_patterns = [
            r'(?i)engine\s+bolted\s+to\s+a\s+skateboard',
            r'(?i)coroner\'s\s+report',
            r'(?i)every\s+component\s+is\s+a\s+slice',
            r'(?i)median\s+is\s+the\s+enemy',
            r'(?i)deviation\s+is\s+the\s+answer',
            r'(?i)production\s+is\s+the\s+proof',
            r'(?i)does\s+it\s+have\s+brakes',
            r'(?i)ouija\s+board',
        ]
        memory_hits = sum(1 for p in memorable_patterns if re.search(p, text))
        memory_residue = min(10, memory_hits * 2)

        # Composite (weighted)
        composite = round(
            anti_median * 0.3 +
            mechanism * 10 * 0.2 +
            reality_anchor * 10 * 0.2 +
            memory_residue * 10 * 0.3
        )

        return {
            "anti_median": anti_median,
            "mechanism": mechanism,
            "reality_anchor": reality_anchor,
            "memory_residue": memory_residue,
            "composite": composite,
            "verdict": "SHIP" if composite >= 70 else "REVISE",
        }
