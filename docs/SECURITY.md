# Security Guide

## Golden rule

Treat all user-entered content as potentially sensitive.

## Never commit secrets

The `.gitignore` excludes `.env`.

Verify before every push:

```bash
git status
git diff --cached
```

## Enterprise data

Before using the system with real project data, obtain approval for:

- LLM provider
- Data classification
- Data retention
- Logging
- API access
- Data residency
- Third-party processing

## Safe development

Use synthetic examples such as:

```text
Customer ID: TEST-001
Loan amount: 500000
Credit score: 780
```

Do not use real customer information.

## Prompt injection

Requirements and documents can contain instructions intended to manipulate the model.

Future production versions should:
- Treat retrieved documents as untrusted data
- Separate system instructions from user content
- Validate generated output
- Apply allowlists to integrations
- Require human approval for external actions

## Human approval

The AI must not automatically:
- Approve/reject loans
- Close defects
- Modify production systems
- Deploy code
- Change test results
- Send customer communications

without an explicit approved workflow.
