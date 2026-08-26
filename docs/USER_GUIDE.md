# User Guide

## Who should use this?

- QA engineers
- QA leads
- Test analysts
- Business analysts
- Product owners
- Developers performing test design
- Automation engineers

## Quick start

1. Start the application.
2. Select the Requirement tab.
3. Paste a user story.
4. Generate the QA Pack.
5. Review the output.
6. Export JSON if needed.

## File input and output

Instead of pasting text, upload a requirement as a PDF, TXT, Markdown, XLSX, or XLSM file.
For Excel input, non-empty cells from all worksheets are read in row order.

Choose TXT, XLSX, PDF, or JSON before generating the QA pack, then download the generated result in that format.

## Recommended input format

Better:

```text
As a customer,
I want to submit a personal loan application,
so that I can receive a lending decision.

Rules:
- Income is mandatory.
- Credit score must be at least 700.
- Loan amount must be between 50,000 and 1,000,000.
- Customer must provide valid identity information.
```

Less useful:

```text
Test loan application.
```

The more business rules you provide, the more useful the generated test artifacts become.

## Reviewing generated tests

Check every generated test for:

1. Correct business rule
2. Correct preconditions
3. Complete steps
4. Observable expected results
5. Correct priority
6. Missing negative paths
7. Missing boundary values
8. Integration dependencies
9. Security implications
10. Data setup requirements

## Using the defect analyzer

Include:
- Actual result
- Expected result
- Steps to reproduce
- Environment
- Error message
- Relevant logs if approved
- Recent change information if known

Example:

```text
Environment: SIT

Steps:
1. Create a valid loan application.
2. Enter income as 50000.
3. Submit the application.

Expected:
Application should be submitted successfully.

Actual:
HTTP 500 returned.

Error:
NullPointerException in income validation.

Recent change:
Income validation service was upgraded yesterday.
```

The tool can suggest investigation paths, but the engineering team must confirm the root cause.

## Demo recommendation

For a manager demonstration:

1. Show architecture.
2. Enter one realistic but synthetic lending requirement.
3. Generate the QA pack.
4. Show requirement gaps.
5. Show scenarios.
6. Show detailed test cases.
7. Show regression recommendations.
8. Enter a synthetic defect.
9. Demonstrate RCA.
10. Explain provider configurability.
11. Explain security controls.
12. Explain future cost optimization.

Do not use confidential client data during the demonstration.
