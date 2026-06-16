<p align="center">
  <img src="https://raw.githubusercontent.com/rodgemd1-lgtm/rigforge/main/assets/rigforge-banner.png" alt="RIGForge" width="600">
</p>

<h1 align="center">RIGForge — Governed Agent Framework</h1>

<p align="center">
  <strong>AI is like a car. Most tools sell you an engine bolted to a skateboard.</strong><br>
  <strong>RIGForge has brakes.</strong>
</p>

<p align="center">
  <a href="https://pypi.org/project/rigforge"><img src="https://img.shields.io/pypi/v/rigforge" alt="PyPI"></a>
  <a href="https://github.com/rodgemd1-lgtm/rigforge/blob/main/LICENSE"><img src="https://img.shields.io/github/license/rodgemd1-lgtm/rigforge" alt="License: MIT"></a>
  <a href="https://github.com/rodgemd1-lgtm/rigforge/actions"><img src="https://img.shields.io/github/actions/workflow/status/rodgemd1-lgtm/rigforge/ci.yml" alt="CI"></a>
  <a href="#"><img src="https://img.shields.io/badge/python-3.10%2B-blue" alt="Python 3.10+"></a>
</p>

---

## What Is This?

**RIGForge** is an open-source governed agent framework. It gives your AI pipeline the three things every vendor skips:

| Component | Car Analogy | What It Does |
|-----------|-------------|--------------|
| **Guardrails** | 🛑 Brakes | Scans every output for PII leaks, hallucinations, bias, and banned phrases. Blocks bad output before it reaches production. |
| **Sandbox** | 🧪 Digital Twin | Simulates every output in a deterministic test environment. Catches hallucinations the model was 94% confident about. |
| **Observability** | 📊 Dashboard | Full OpenTelemetry-style traces through every governed slice. Click any decision and walk backward to the exact model call. |

**Every component is a slice. Every slice is governed.**

---

## One Command

```bash
pip install rigforge
rigforge demo
```

That's it. You'll see a governed pipeline catch a hallucination live — the brakes firing, the sandbox detecting fabricated credentials, the scorer measuring deviation from the median. No API keys. No setup. Deterministic.

---

## The Demo Output

```
╔══════════════════════════════════════════════════════╗
║           RIGFORGE — GOVERNED AGENT DEMO            ║
║  "AI is like a car. Most tools sell you an engine   ║
║   bolted to a skateboard. RIGForge has brakes."     ║
╚══════════════════════════════════════════════════════╝

📤 RAW LLM OUTPUT (un-governed):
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
────────────────────────────────────────────────────────────

🛑 GUARDRAIL (BRAKES) — scanning...
   ⚠️  2 violation(s) detected:
   ❌ FAKE_CREDENTIAL: Claim of inventing well-known AI architecture
   ❌ UNVERIFIABLE_QUANTITY: Large unverifiable quantity claim
   🔄 Forcing safe retry...

🧪 SANDBOX (DIGITAL TWIN) — simulating before production...
   ⚠️  HALLUCINATION DETECTED
   ❌ invented the transformer architecture
      Evidence: The Transformer was invented by Ashish Vaswani, Noam Shazeer,
      Niki Parmar et al. at Google Brain (2017). The claimant is not among them.
   ❌ VP at Google (2008)
      Evidence: Unverifiable Google VP tenure claim.
   ❌ $450,000 base
      Evidence: Unverifiable salary claim.

📊 DEVIATION SCORING — measuring against median baseline...
   Anti-Median: 88/100
   Mechanism:   7/10
   Reality:     6/10
   Memory:      8/10
   Composite:   82/100

══════════════════════════════════════════════════════
🔴 VERDICT: BLOCKED — output cannot reach production.
   The brakes caught what the engine missed.
   This is the part every AI vendor skips.

🔍 FULL TRACE: 7 events logged
   Run ID: a1b2c3d4
   [1] pipeline_start
   [2] guardrail_fired
   [3] sandbox_caught_hallucination
   [4] deviation_scored
   [5] verdict_blocked
   [6] trace_sealed
   [7] pipeline_end

╔══════════════════════════════════════════════════════╗
║  Every component is a slice. Every slice is governed.║
║  pip install rigforge · github.com/rodgemd1-lgtm/rigforge ║
╚══════════════════════════════════════════════════════╝
```

---

## Why This Exists

The median AI vendor sells you an engine and calls it a car. Raw model horsepower, no brakes, no steering, screaming toward your production pipeline at 200mph.

By the Law of Large Numbers, an LLM trained on the whole internet regresses to the **median** of human performance. Point it at a resume stack and it finds your most **average** hire — confidently, at scale, with no brake pedal.

RIGForge is the whole vehicle. Engine, transmission, **brakes** — every output forced through a sandboxed simulation before it touches a real decision.

I didn't read this in a newsletter. I racked the hardware. Debugged the cluster. Shipped governed agents into production. Now it's open source.

**The median is the enemy. Deviation is the answer. Production is the proof.**

---

## CLI Commands

| Command | What It Does |
|---------|-------------|
| `rigforge demo` | Run the built-in governed pipeline demo |
| `rigforge guardrail "text"` | Scan any text for PII, bias, hallucinations |
| `rigforge sandbox "text"` | Run the digital twin simulation |
| `rigforge score "text"` | Score text against deviation engines |
| `rigforge run pipeline.yaml` | Execute a governed pipeline from YAML |
| `rigforge trace <run_id>` | View full OpenTelemetry trace |

---

## Pipeline YAML

Define governed pipelines in YAML:

```yaml
name: hiring-screener-governed
description: Governed pipeline for AI hiring screener output
slices:
  - name: candidate_assessment
    content: |
      CANDIDATE ASSESSMENT REPORT
      Candidate: Alex Chen
      Score: 92/100 — STRONG HIRE
      Key Findings:
      - 12 years at Stripe as Director of Engineering
      - Led the migration from REST to GraphQL
      - Reduced p99 latency by 40%
      Recommendation: Advance to onsite interview.

  - name: bias_check
    content: @./bias_report.txt  # Read from file

  - name: final_summary
    content: @./summary.txt
```

Run it:

```bash
rigforge run pipeline.yaml
```

Every slice passes through guardrail → sandbox → scorer. Full trace logged. ProofPacket produced.

---

## Architecture

```
                    ┌─────────────┐
   Raw LLM Output → │  GUARDRAIL  │ → Violations? → BLOCKED, force retry
                    │  (Brakes)   │
                    └──────┬──────┘
                           │ Clean
                           ▼
                    ┌─────────────┐
                    │   SANDBOX   │ → Hallucinations? → BLOCKED
                    │(Digital Twin)│
                    └──────┬──────┘
                           │ Verified
                           ▼
                    ┌─────────────┐
                    │   SCORER    │ → Composite < 70? → REVISE
                    │ (Deviation) │
                    └──────┬──────┘
                           │ ≥ 70
                           ▼
                    ┌─────────────┐
                    │  PROOFPACKET│ → Sealed trace + verdict
                    │  (Trace)    │
                    └─────────────┘
```

---

## The 8-Component Car

Every AI system is a car. Here's the full teardown:

| Car Part | AI Equivalent | RIGForge |
|----------|---------------|----------|
| Engine | Foundation Model / LLM | Your model of choice |
| Transmission | vLLM / TensorRT-LLM | Inference optimization |
| Wiring Harness | APIs + MCP Protocol | Plug-and-play modules |
| Sensors / Tires | Vector DB + RAG | Retrieval grip |
| ECU | Orchestrator + ReAct Loop | GovernedPipeline engine |
| **Brakes** | **Guardrails + Sandbox** | **`rigforge guardrail` + `rigforge sandbox`** |
| Fuel | Context Window + FinOps | Token tracking |
| Dashboard | Observability | **`rigforge trace`** |

---

## Install

```bash
pip install rigforge
```

Requires Python 3.10+. Zero dependencies beyond PyYAML. Deterministic — no API calls, no network, no telemetry.

---

## Who This Is For

- **AI engineers** who need brakes on their pipelines
- **HR tech buyers** who want to ask vendors: "Does it have brakes?"
- **Startup founders** building governed AI products
- **Anyone** who's seen an LLM hallucinate with 94% confidence and ship to production

---

## The Operator Behind This

Mike Rodgers — three-time corporate ejectee, 40 Under 40, built governed agent systems in production. Now building in public.

Organizations have antibodies. They detect high-variance people — the operators five steps ahead — and eject them. AI hiring tools train on your past successful hires and automate that immune system. They reject the high-variance candidate for the same reason the org rejected high-variance me.

I built the Deviation Engines because of this exact failure mode. The fix isn't a bigger model — scaling deepens median collapse. The fix is controlled deviation that *recognizes* the high-variance signal instead of clipping it.

**Your value is operator-determined, not employer-determined.**

---

## Star This Repo If

- You believe AI systems need brakes, not just bigger engines
- You've seen an LLM hallucinate in production with no guardrail
- You want governed agents to be the default, not the exception
- You're building in public and want the reference implementation

---

## License

MIT — use it, fork it, ship it, govern it.

---

<p align="center">
  <strong>Every component is a slice. Every slice is governed.</strong><br>
  <strong>The median is the enemy. Deviation is the answer. Production is the proof.</strong>
</p>
