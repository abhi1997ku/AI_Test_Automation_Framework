# Evaluation Strategy

## Why evaluation matters

A QA assistant should not be judged only by whether the model produces fluent text. It should be evaluated against QA usefulness and correctness.

## Suggested evaluation dimensions

| Dimension | Question |
|---|---|
| Requirement coverage | Did the output cover stated rules? |
| Negative coverage | Were invalid paths included? |
| Boundary coverage | Were limits tested? |
| Traceability | Can tests be linked to requirements? |
| Actionability | Can a tester execute the test? |
| Hallucination rate | Did the model invent unsupported facts? |
| Duplicate rate | Are scenarios meaningfully different? |
| Human acceptance | Would a QA lead approve the artifacts? |

## Golden dataset

Create 20–50 sanitized requirements representing common workflows.

For each requirement, maintain a human-reviewed expected QA pack.

Run the assistant against the dataset whenever prompts/models change.

## Release gate

A production release should define minimum thresholds for:
- Requirement coverage
- Critical negative-path coverage
- Schema validity
- Hallucination rate
- Human acceptance score
- API error rate

Never use an LLM model upgrade in production without re-running the evaluation set.
