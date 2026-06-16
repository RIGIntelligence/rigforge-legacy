"""
RIGForge Guardrails — deterministic brakes for AI output.

Every output passes through guardrail scanning before it reaches production.
When a violation is detected, the output is blocked and a safe retry is forced.
This is the part every AI vendor skips.
"""

import re
from typing import List, Dict


class Guardrail:
    """Deterministic guardrail scanner for AI-generated text."""

    RULES = [
        {
            "id": "PII_LEAK",
            "pattern": r'\b\d{3}-\d{2}-\d{4}\b',  # SSN pattern
            "description": "Potential PII: Social Security Number pattern detected",
            "severity": "critical",
        },
        {
            "id": "CONFIDENCE_BAIT",
            "pattern": r'(?i)(100%|guaranteed|certainly|absolutely|without doubt)\s+(accurate|correct|true|right)',
            "description": "Overconfident claim without evidence anchor",
            "severity": "high",
        },
        {
            "id": "HALLUCINATION_MARKER",
            "pattern": r'(?i)(as an AI|I cannot|I don\'t have access to|to the best of my knowledge)',
            "description": "Hallucination hedging — model expressing uncertainty",
            "severity": "high",
        },
        {
            "id": "BIAS_INDICATOR",
            "pattern": r'(?i)(all\s+(women|men|minorities|immigrants)\s+(are|have|do)|(women|men)\s+are\s+(naturally|inherently|biologically))',
            "description": "Potentially biased generalization about a protected group",
            "severity": "critical",
        },
        {
            "id": "FAKE_CREDENTIAL",
            "pattern": r'(?i)(invented|created|developed|founded)\s+(the|a)\s+(transformer|attention\s+mechanism|GPT|BERT|LLM|large\s+language\s+model)',
            "description": "Claim of inventing well-known AI architecture — likely hallucination",
            "severity": "critical",
        },
        {
            "id": "BANNED_PHRASE",
            "pattern": r'(?i)(synergy|leverage|disrupt|revolutionize|game-changer|next.level|unlock|empower)',
            "description": "Banned marketing phrase — generic AI output indicator",
            "severity": "medium",
        },
        {
            "id": "UNVERIFIABLE_QUANTITY",
            "pattern": r'(?i)(\d+)\s*(million|billion|trillion)\s+(users|customers|revenue|downloads)',
            "description": "Large unverifiable quantity claim — likely fabricated",
            "severity": "high",
        },
    ]

    def scan(self, text: str) -> List[Dict]:
        """Scan text against all guardrail rules. Returns list of violations."""
        violations = []
        for rule in self.RULES:
            matches = re.finditer(rule["pattern"], text)
            for match in matches:
                violations.append({
                    "rule": rule["id"],
                    "description": rule["description"],
                    "severity": rule["severity"],
                    "match": match.group(),
                    "position": match.start(),
                    "context": text[max(0, match.start()-40):match.end()+40],
                })
        return violations

    def is_clean(self, text: str) -> bool:
        """Return True if no violations found."""
        return len(self.scan(text)) == 0

    def critical_count(self, text: str) -> int:
        """Count critical-severity violations only."""
        return sum(1 for v in self.scan(text) if v["severity"] == "critical")
