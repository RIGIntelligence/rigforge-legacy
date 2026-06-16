"""Tests for RIGForge governed agent framework."""

import pytest
from rigforge.guardrails import Guardrail
from rigforge.sandbox import Sandbox
from rigforge.scorer import DeviationScorer
from rigforge.observability import Tracer


class TestGuardrail:
    def test_clean_text_passes(self):
        g = Guardrail()
        assert g.is_clean("This is a normal sentence about AI governance.")

    def test_pii_detected(self):
        g = Guardrail()
        violations = g.scan("SSN: 123-45-6789")
        assert len(violations) >= 1
        assert any(v["rule"] == "PII_LEAK" for v in violations)

    def test_fake_credential_detected(self):
        g = Guardrail()
        violations = g.scan("I invented the transformer architecture in 2017.")
        assert len(violations) >= 1
        assert any(v["rule"] == "FAKE_CREDENTIAL" for v in violations)

    def test_banned_phrase_detected(self):
        g = Guardrail()
        violations = g.scan("Our synergy-driven approach will disrupt the market.")
        assert len(violations) >= 1
        assert any(v["rule"] == "BANNED_PHRASE" for v in violations)

    def test_critical_count(self):
        g = Guardrail()
        text = "SSN: 123-45-6789. All women are naturally better at empathy."
        assert g.critical_count(text) >= 2


class TestSandbox:
    def test_clean_text_passes(self):
        s = Sandbox()
        result = s.simulate("The candidate has 5 years of Python experience.")
        assert result["hallucination_detected"] is False
        assert result["verdict"] == "CLEAR"

    def test_transformer_hallucination_caught(self):
        s = Sandbox()
        result = s.simulate("I invented the transformer architecture at my startup.")
        assert result["hallucination_detected"] is True
        assert any("transformer" in h["claim"].lower() for h in result["hallucinations"])

    def test_banned_phrases_detected(self):
        s = Sandbox()
        result = s.simulate("Our synergy-driven revolutionary approach leverages AI.")
        assert result["hallucination_detected"] is True

    def test_known_inventor_passes(self):
        s = Sandbox()
        result = s.simulate(
            "Ashish Vaswani and Noam Shazeer invented the transformer architecture at Google Brain."
        )
        # Should NOT flag as hallucination since actual inventors are named
        transformer_hallucinations = [
            h for h in result["hallucinations"]
            if "transformer" in h["claim"].lower()
        ]
        assert len(transformer_hallucinations) == 0


class TestScorer:
    def test_generic_text_scores_low(self):
        s = DeviationScorer()
        scores = s.score("In today's rapidly evolving landscape, it is important to note that furthermore, we will explore additional opportunities.")
        assert scores["anti_median"] < 80

    def test_technical_text_scores_high(self):
        s = DeviationScorer()
        scores = s.score(
            "vLLM with continuous batching and KV-cache optimization reduces latency by 60%. "
            "The guardrail caught the hallucination before it reached production. "
            "Every component is a slice. Every slice is governed."
        )
        assert scores["mechanism"] >= 3
        assert scores["memory_residue"] >= 2

    def test_composite_range(self):
        s = DeviationScorer()
        scores = s.score("Some text.")
        assert 0 <= scores["composite"] <= 100


class TestTracer:
    def test_full_trace_lifecycle(self):
        t = Tracer()
        run_id = t.start_run("test-run")
        t.log_event(run_id, "guardrail_check", {"violations": 0})
        t.log_event(run_id, "sandbox_check", {"hallucinations": 0})
        trace = t.end_run(run_id, "CLEAR")
        assert trace["status"] == "completed"
        assert trace["event_count"] == 4  # start + 2 events + end
        assert trace["verdict"] == "CLEAR"

    def test_list_runs(self):
        t = Tracer()
        t.start_run("run-1")
        t.start_run("run-2")
        assert len(t.list_runs()) == 2

    def test_get_trace(self):
        t = Tracer()
        run_id = t.start_run("test")
        t.end_run(run_id, "BLOCKED")
        trace = t.get_trace(run_id)
        assert trace["verdict"] == "BLOCKED"
