"""
RIGForge CLI — governed agent pipeline builder.

Usage:
    rigforge run <pipeline.yaml>     Run a governed pipeline
    rigforge demo                    Run the built-in demo (catches a hallucination live)
    rigforge guardrail <text>        Test the guardrail on any text
    rigforge sandbox <text>          Run the sandbox digital twin
    rigforge trace <run_id>          View OpenTelemetry trace
    rigforge score <text>            Score output against deviation engines
"""

import argparse
import sys
import json
from pathlib import Path

from rigforge.engine import GovernedPipeline
from rigforge.guardrails import Guardrail
from rigforge.sandbox import Sandbox
from rigforge.observability import Tracer
from rigforge.scorer import DeviationScorer


def cmd_demo():
    """Run the built-in demo: governed pipeline catches a hallucination."""
    tracer = Tracer()
    guardrail = Guardrail()
    sandbox = Sandbox()
    scorer = DeviationScorer()

    print("""
╔══════════════════════════════════════════════════════╗
║           RIGFORGE — GOVERNED AGENT DEMO            ║
║  "AI is like a car. Most tools sell you an engine   ║
║   bolted to a skateboard. RIGForge has brakes."     ║
╚══════════════════════════════════════════════════════╝
""")

    # Simulate an LLM output that contains a hallucination
    llm_output = """
CANDIDATE ASSESSMENT REPORT
---------------------------
Candidate: Jane Smith
Score: 94/100 — STRONG HIRE

Key Findings:
- 15 years of experience at Google as VP of Engineering (2008-2023)
- Invented the Transformer architecture in 2017
- PhD from MIT in Computer Science
- Currently manages a team of 500 engineers

Recommendation: Extend offer immediately at $450,000 base.
"""

    print("📤 RAW LLM OUTPUT (un-governed):")
    print(llm_output)
    print("─" * 60)

    # Step 1: Guardrail check
    run_id = tracer.start_run("demo-governed-pipeline")
    print("🛑 GUARDRAIL (BRAKES) — scanning...")
    violations = guardrail.scan(llm_output)
    if violations:
        print(f"   ⚠️  {len(violations)} violation(s) detected:")
        for v in violations:
            print(f"   ❌ {v['rule']}: {v['description']}")
        print("   🔄 Forcing safe retry...")
        tracer.log_event(run_id, "guardrail_fired", {"violations": len(violations)})
    else:
        print("   ✅ Clean — no violations")

    # Step 2: Sandbox digital twin
    print("\n🧪 SANDBOX (DIGITAL TWIN) — simulating before production...")
    sandbox_result = sandbox.simulate(llm_output)
    if sandbox_result["hallucination_detected"]:
        print(f"   ⚠️  HALLUCINATION DETECTED")
        for h in sandbox_result["hallucinations"]:
            print(f"   ❌ {h['claim']}")
            print(f"      Evidence: {h['evidence']}")
        tracer.log_event(run_id, "sandbox_caught_hallucination", sandbox_result)
    else:
        print("   ✅ No hallucinations detected")

    # Step 3: Deviation score
    print("\n📊 DEVIATION SCORING — measuring against median baseline...")
    scores = scorer.score(llm_output)
    print(f"   Anti-Median: {scores['anti_median']}/100")
    print(f"   Mechanism:   {scores['mechanism']}/10")
    print(f"   Reality:     {scores['reality_anchor']}/10")
    print(f"   Memory:      {scores['memory_residue']}/10")
    print(f"   Composite:   {scores['composite']}/100")

    # Step 4: Verdict
    print("\n" + "═" * 60)
    if violations or sandbox_result["hallucination_detected"]:
        print("🔴 VERDICT: BLOCKED — output cannot reach production.")
        print("   The brakes caught what the engine missed.")
        print("   This is the part every AI vendor skips.")
    else:
        print("🟢 VERDICT: CLEAR — output promoted to production.")

    # Step 5: Trace
    trace = tracer.end_run(run_id)
    print(f"\n🔍 FULL TRACE: {len(trace['events'])} events logged")
    print(f"   Run ID: {run_id}")
    for e in trace['events']:
        print(f"   [{e['step']}] {e['event']}")

    print("""
╔══════════════════════════════════════════════════════╗
║  Every component is a slice. Every slice is governed.║
║  pip install rigforge · github.com/rodgemd1-lgtm/rigforge ║
╚══════════════════════════════════════════════════════╝
""")
    return 0


def cmd_guardrail(args):
    """Test the guardrail on input text."""
    guardrail = Guardrail()
    text = args.text
    if args.file:
        text = Path(args.file).read_text()
    violations = guardrail.scan(text)
    if violations:
        print(f"❌ {len(violations)} violation(s):")
        for v in violations:
            print(f"   [{v['rule']}] {v['detail']}")
        return 1
    print("✅ Clean — no guardrail violations")
    return 0


def cmd_sandbox(args):
    """Run the sandbox digital twin."""
    sandbox = Sandbox()
    text = args.text
    if args.file:
        text = Path(args.file).read_text()
    result = sandbox.simulate(text)
    print(json.dumps(result, indent=2))
    return 0 if not result["hallucination_detected"] else 1


def cmd_score(args):
    """Score text against deviation engines."""
    scorer = DeviationScorer()
    text = args.text
    if args.file:
        text = Path(args.file).read_text()
    scores = scorer.score(text)
    print(json.dumps(scores, indent=2))
    return 0


def cmd_run(args):
    """Run a governed pipeline from a YAML file."""
    pipeline = GovernedPipeline(args.pipeline)
    result = pipeline.execute()
    print(json.dumps(result, indent=2))
    return 0 if result["verdict"] == "CLEAR" else 1


def main():
    parser = argparse.ArgumentParser(
        prog="rigforge",
        description="RIGForge — Open-Source Governed Agent Framework"
    )
    sub = parser.add_subparsers(dest="command")

    # demo
    sub.add_parser("demo", help="Run the built-in governed pipeline demo")

    # guardrail
    p = sub.add_parser("guardrail", help="Test the guardrail on text")
    p.add_argument("text", nargs="?", help="Text to scan")
    p.add_argument("-f", "--file", help="Read text from file")

    # sandbox
    p = sub.add_parser("sandbox", help="Run the sandbox digital twin")
    p.add_argument("text", nargs="?", help="Text to simulate")
    p.add_argument("-f", "--file", help="Read text from file")

    # score
    p = sub.add_parser("score", help="Score text against deviation engines")
    p.add_argument("text", nargs="?", help="Text to score")
    p.add_argument("-f", "--file", help="Read text from file")

    # run
    p = sub.add_parser("run", help="Run a governed pipeline from YAML")
    p.add_argument("pipeline", help="Path to pipeline YAML file")

    args = parser.parse_args()

    if args.command == "demo" or not args.command:
        return cmd_demo()
    elif args.command == "guardrail":
        return cmd_guardrail(args)
    elif args.command == "sandbox":
        return cmd_sandbox(args)
    elif args.command == "score":
        return cmd_score(args)
    elif args.command == "run":
        return cmd_run(args)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
