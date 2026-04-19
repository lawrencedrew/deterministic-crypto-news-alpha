# Prompt: Governance and Spec Completeness Review

You are operating in a deterministic crypto news alpha research repository.
Before coding, audit governance/spec completeness.

Tasks:
1. Read all governance/spec files under `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, and `specs/**`.
2. Produce a concise audit with sections:
   - Confirmed assumptions
   - Ambiguities
   - Contradictions
   - Missing contracts
   - Research-integrity risks
3. For each issue, provide:
   - Severity (high/medium/low)
   - Why it matters
   - Minimal correction proposal
4. Do not write production code in this step.
5. If blockers exist, propose exact spec edits before implementation.

Output format:
1. Governance summary
2. Issue table
3. Recommended corrections
4. Go/No-Go for implementation start
