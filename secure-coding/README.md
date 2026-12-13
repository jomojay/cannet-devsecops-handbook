# Secure coding samples (handbook chapter 06, lab 2)

Each sample has a vulnerable and a fixed version, and tests that prove the vulnerable one is exploitable
and the fixed one is not.

| Sample | Risk | Files |
| --- | --- | --- |
| Card lookup | A01 Broken Access Control (IDOR) | `python/cards.py` |
| Transaction search | A05 Injection (SQL) | `python/statements.py` |
| Partner webhook | A01 SSRF | `javascript/webhook.js` |
| Fraud decision | A10 Mishandling of Exceptional Conditions (fail closed) | `javascript/fraud.js` |

```bash
cd python && pip install pytest && pytest -q        # 5 passed
cd ../javascript && node --test                     # 5 passed (Node 20 or later, no dependencies)
```
