# AI Act and GDPR notes: CanNet Assist (PP-10, fill in)

Handbook chapter 15. CanNet Assist is the retrieval assistant; it is NOT the high-risk credit model.

## Risk class
- CanNet Assist: not high-risk. **Article 50 transparency** applies: users must be told they are talking to an AI.
  (The credit model is high-risk under Annex III; do not confuse the two.)
- One sentence on why your build is not high-risk (read-only answers, no decision about a person's rights).

## What users must be told
- A clear notice in the app that this is an AI assistant, that answers may be wrong, and how to reach a human.

## What is logged, and for how long
- Prompts, retrieved document IDs (not full content), the answer, and any guardrail that fired.
- Personal data in logs is masked (see the output guard). Retention: <your choice, with a reason>.

## Data governance
- Knowledge base is approved documents only, with change control. No learning from customer chats (LLM04).
- Retrieval runs as the signed-in user, so the model only sees what that user may see (LLM02).
