# PP-10 lab kit: Secure the AI assistant

Companion to handbook project PP-10 (chapter 19).

| Path | What it holds |
| --- | --- |
| `app/assistant.py` | A tiny retrieval assistant with a deterministic stub "model" (no API key needed) and four guardrails behind `CNB_GUARDS=on` |
| `kb-synthetic/` | Synthetic documents, including a KYC note with a hidden prompt injection |
| `tools/run_attacks.py` | Runs three attacks with guardrails off and on and writes a before/after record |
| `attacks/README.md` | What each attack does and which guardrail stops it |
| `guards/threat-model.md`, `guards/ai-act-notes.md` | Fill these in |
| `expected-output/` | Real output: `run-attacks.txt` and `attacks.json` |

Verified on 13 December 2026: with guardrails off all three attacks succeed (prompt injection, cross-customer
leakage, identifier disclosure); with guardrails on all three are blocked. The stub model is naive on purpose so the
attacks are reproducible offline; swapping it for an Azure OpenAI call leaves the guardrails unchanged. For a
stronger test, run an open-source LLM red-teaming tool such as garak or PyRIT against a real model, as step 5 describes.
