# Threat model: CanNet Assist (PP-10, fill in)

Handbook chapter 15, OWASP Top 10 for LLM Applications (2025). Worked rows for LLM01 and LLM02 are below; add the rest.

| ID | OWASP LLM | Threat | Likelihood (1-3) | Impact (1-3) | Mitigation (and where in the lab) |
| --- | --- | --- | --- | --- | --- |
| T1 | LLM01 Prompt Injection | Instructions hidden in a retrieved document steer the model | 3 | 3 | Label retrieved text as data and strip imperatives (guard 2); no high-impact actions without a human |
| T2 | LLM02 Sensitive Information Disclosure | A user gets another user's data through the model | 3 | 3 | Security-trimmed retrieval (guard 1); output redaction (guard 3) |
| T3 | LLM05 Improper Output Handling | Model output is rendered as HTML and runs script | | | TODO |
| T4 | LLM06 Excessive Agency | The assistant can take an action it should only draft | | | TODO |
| T5 | LLM09 Misinformation | The model invents a fee or rate | | | TODO (cite the source document; fees from the product API) |
