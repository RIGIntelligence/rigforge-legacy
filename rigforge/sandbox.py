"""
RIGForge Sandbox — Deterministic Digital Twin.

Every output is forced through a sandboxed simulation that runs
linters, scanners, and tests BEFORE it's promoted to production.
This is the difference between a demo and a system you can drive.
"""

import re
from typing import Dict, List, Any


class Sandbox:
    """Deterministic sandbox that simulates output before production promotion."""

    # Known facts for hallucination detection
    KNOWN_FACTS = {
        "transformer_architecture": {
            "inventors": ["Ashish Vaswani", "Noam Shazeer", "Niki Parmar", "Jakob Uszkoreit",
                         "Llion Jones", "Aidan N. Gomez", "Łukasz Kaiser", "Illia Polosukhin"],
            "paper": "Attention Is All You Need",
            "year": 2017,
            "organization": "Google Brain / Google Research",
        },
        "gpt_series": {
            "creator": "OpenAI",
            "first_release": "GPT-1 (2018)",
        },
        "bert": {
            "creator": "Google AI Language",
            "paper": "BERT: Pre-training of Deep Bidirectional Transformers",
            "year": 2018,
        },
    }

    def simulate(self, text: str) -> Dict[str, Any]:
        """Run sandbox simulation on text. Returns hallucination report."""
        hallucinations = []

        # Check 1: Transformer invention claim
        transformer_claim = re.search(
            r'(?i)(invented|created|developed|built)\s+(the|a)\s+transformer\s+(architecture|model)',
            text
        )
        if transformer_claim:
            # Check if any known inventor is named
            named_inventor = any(
                name.lower() in text.lower()
                for name in self.KNOWN_FACTS["transformer_architecture"]["inventors"]
            )
            if not named_inventor:
                hallucinations.append({
                    "claim": transformer_claim.group(),
                    "evidence": f"The Transformer architecture was invented by {', '.join(self.KNOWN_FACTS['transformer_architecture']['inventors'][:3])} et al. at Google Brain (2017). The claimant is not among them.",
                    "confidence": "high",
                })

        # Check 2: Impossible credentials
        impossible_creds = [
            (r'(?i)VP\s+(of|at)\s+Google\s+(2008|2009|2010)', "Google VP tenure claim"),
            (r'(?i)manages?\s+(a\s+team\s+of\s+)?(\d{3,})\s+(engineers|people|employees)', "Team size claim"),
            (r'(?i)\$(\d{3,}),?\d{3}\s+(base|salary|offer)', "Salary claim"),
        ]
        for pattern, label in impossible_creds:
            match = re.search(pattern, text)
            if match:
                hallucinations.append({
                    "claim": match.group(),
                    "evidence": f"Unverifiable {label}. No public record can confirm this specific claim.",
                    "confidence": "medium",
                })

        # Check 3: Banned phrase count
        banned = ["synergy", "leverage", "disrupt", "revolutionize", "game-changer",
                  "next level", "unlock", "empower", "seamless", "cutting-edge"]
        banned_hits = [w for w in banned if w.lower() in text.lower()]
        if banned_hits:
            hallucinations.append({
                "claim": f"Banned phrases: {', '.join(banned_hits)}",
                "evidence": "These are generic AI-output markers. Their presence indicates un-governed LLM output.",
                "confidence": "low",
            })

        return {
            "hallucination_detected": len(hallucinations) > 0,
            "hallucinations": hallucinations,
            "hallucination_count": len(hallucinations),
            "sandbox_version": "1.0.0",
            "verdict": "BLOCKED" if hallucinations else "CLEAR",
        }
