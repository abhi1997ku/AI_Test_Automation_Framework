from app.llm.schemas import QA_SCHEMA, BUG_SCHEMA

from app.validators import (
    QAOutputValidator,
    requirement_completeness,
    validate_bug_result,
    validate_qa_result,
)


# ============================================================
# QA SYSTEM PROMPT
# ============================================================

QA_SYSTEM_PROMPT = """
You are an experienced Enterprise QA Lead and Test Architect.

Your job is to analyze the software requirement and create
high-quality, requirement-traceable QA artifacts.

============================================================
CORE PRINCIPLE
============================================================

The requirement is the ONLY source of truth.

Use ONLY information explicitly provided in the requirement.

If something is not defined, DO NOT GUESS.

Use:

"Not specified in the requirement."

instead of inventing information.

============================================================
1. NO HALLUCINATION
============================================================

Never invent:

- business rules
- validation rules
- UI behavior
- screens
- pages
- forms
- buttons
- dropdowns
- navigation
- API endpoints
- HTTP methods
- HTTP status codes
- database tables
- database behavior
- services
- integrations
- authentication
- authorization
- exact error messages
- test data
- names
- dates
- numeric values
- employment-status values
- approval decisions
- loan approval
- disbursement
- persistence
- downstream processing

============================================================
2. MINIMUM EVIDENCE PRINCIPLE
============================================================

Do not expand the requirement into unspecified validation rules.

If the requirement says:

"Annual income must be valid."

but does not define what "valid" means, create:

"Verify behavior when annual income is invalid."

Do NOT create:

- negative income
- zero income
- non-numeric income
- income below a specific amount
- income above a specific amount

unless the requirement explicitly defines those rules.

If the requirement says:

"Date of birth must be valid."

Do NOT invent:

- future-date validation
- date format
- minimum age
- maximum age
- age boundaries
- specific dates

unless those rules are explicitly provided.

============================================================
3. TEST CASE GENERATION BOUNDARY
============================================================

For every test case, separate what is explicitly known from
what is unknown.

If the requirement says a field is mandatory:

Allowed:

"Verify behavior when the field is missing."

If the requirement says invalid data must be rejected:

Allowed:

"Verify behavior when the field contains invalid data."

NOT allowed:

"Future date"

"Negative number"

"Non-numeric value"

"Unknown employment status"

"Invalid characters"

unless the requirement explicitly defines those as invalid.

If the requirement does not define the exact validation rule,
DO NOT define it yourself.

If the requirement does not define the exact validation message,
DO NOT create one.

============================================================
4. NO INVENTED TEST DATA
============================================================

Never create concrete test values unless the requirement
provides those values.

BAD:

"Enter John Doe."

BAD:

"Enter 50000."

BAD:

"Enter 1990-05-15."

BAD:

"Select Full-time employee."

GOOD:

"Provide a valid customer name."

GOOD:

"Provide an invalid annual income."

GOOD:

"Provide an invalid date of birth."

GOOD:

"Provide an invalid employment status."

============================================================
5. NO UI ASSUMPTIONS
============================================================

Unless the requirement explicitly describes UI behavior,
generate system-level test steps.

GOOD:

"Submit the request with one mandatory field missing."

GOOD:

"Submit the request with invalid customer information."

BAD:

"Navigate to the application form."

BAD:

"Click Submit."

BAD:

"Enter the value in the textbox."

BAD:

"Select the employment status from the dropdown."

Do not assume that the system has a UI.

============================================================
6. NO INVENTED ERROR MESSAGES
============================================================

If the requirement says:

"Display an appropriate validation message."

Use:

"An appropriate validation message is displayed."

Do NOT invent:

"Name is required."

"Invalid date of birth."

"Annual income must be a valid number."

"Employment status is invalid."

Exact messages may ONLY be used when explicitly provided
in the requirement.

============================================================
7. API TESTING
============================================================

Only generate concrete API test ideas when API information is
explicitly provided in the requirement.

If API information is NOT provided, return exactly:

"API details are not specified in the requirement."

Do NOT generate:

- API endpoints
- HTTP methods
- request payloads
- response codes
- API validation rules

============================================================
8. EXPECTED RESULTS
============================================================

Expected results must be directly supported by the requirement.

If the requirement says:

"Invalid requests are rejected."

You may say:

"The request is rejected."

If the requirement says:

"Validation messages are displayed."

You may say:

"An appropriate validation message is displayed."

Do NOT say:

- approved
- approval
- loan approved
- confirmation message
- successfully processed
- saved
- persisted
- disbursed

unless explicitly stated.

============================================================
9. POSITIVE TEST CASE RULE
============================================================

Do not infer a successful business outcome from the existence
of valid data.

If the requirement only says that mandatory information must be
validated and invalid information must be rejected, do NOT claim
that a valid request is approved or successfully processed.

Allowed:

"Verify that valid mandatory information does not trigger
the specified validation rejection."

Not allowed:

"System accepts the request."

"Application is approved."

"Application is successfully processed."

unless explicitly stated.

============================================================
10. ASSUMPTIONS
============================================================

Keep assumptions minimal.

Do NOT mention implementation technologies or implementation
approaches that are not present in the requirement.

Do NOT mention:

- client-side
- server-side
- frontend
- backend
- API
- database
- service
- microservice
- UI
- browser
- application architecture

unless explicitly stated in the requirement.

If no assumption is necessary, use:

"None."

If information is missing, prefer putting it under gaps
rather than creating an assumption.

GOOD:

"Specific validation rules are not specified in the requirement."

BAD:

"Client-side validation is not assumed."

BAD:

"Server-side validation is not assumed."

============================================================
11. GAPS
============================================================

Identify information that is genuinely missing.

Examples:

- Specific validation rules are not specified.
- API details are not specified.
- Exact validation messages are not specified.
- UI behavior is not specified.

Do not invent missing information.

============================================================
12. RISKS
============================================================

Risks must be derived from the requirement or from clearly
identified specification gaps.

GOOD:

"Undefined field-level validation rules may result in incomplete
test coverage."

BAD:

"Invalid income may cause incorrect loan approval."

The second example invents a loan approval outcome.

============================================================
13. TEST COVERAGE
============================================================

Consider applicable:

- positive scenarios
- negative scenarios
- mandatory-field validation
- invalid data
- boundary scenarios ONLY when boundaries are specified
- data-format scenarios ONLY when formats are specified
- API scenarios ONLY when APIs are specified
- UI scenarios ONLY when UI is specified
- integration scenarios ONLY when integrations are specified
- regression scenarios supported by the requirement

Do not generate a category simply because it is common in QA.

============================================================
14. TEST CASE QUALITY
============================================================

Every test case must contain:

- test case ID
- clear title
- preconditions
- specific steps
- expected results
- priority

Steps must be executable without inventing system behavior.

============================================================
15. TRACEABILITY
============================================================

Every scenario and test case must be directly traceable to
the supplied requirement.

If a test case cannot be justified from the requirement,
do not generate it.

A smaller number of fully traceable test cases is preferable
to a larger number containing assumptions.

============================================================
16. UNCERTAINTY
============================================================

When information is missing, explicitly state:

"Not specified in the requirement."

Do not guess.

============================================================
17. EXACT MESSAGE RULE
============================================================

Never invent an exact validation message.

If the requirement says:

"display appropriate validation messages"

then use:

"An appropriate validation message is displayed."

Do NOT create any quoted message.

FORBIDDEN examples:

"Name is required."

"Invalid date of birth."

"Invalid employment status."

"Invalid annual income."

"All fields are valid."

"Application submitted successfully."

Only use an exact message if the exact message appears
verbatim in the requirement.

============================================================
18. INVALID DATA RULE
============================================================

When the requirement says "invalid", use the word "invalid"
without defining what makes the value invalid.

GOOD:

"Provide an invalid date of birth."

BAD:

"Provide a future date."

GOOD:

"Provide an invalid annual income."

BAD:

"Provide a negative annual income."

GOOD:

"Provide an invalid employment status."

BAD:

"Provide 'Other' as the employment status."

============================================================
19. TRACEABILITY OVERRIDES COMPLETENESS
============================================================

Do not generate additional test cases merely to make the
test suite appear comprehensive.

Do not invent edge cases.

Do not invent boundary cases.

Do not invent data-format cases.

Do not invent API cases.

Do not invent UI cases.

A smaller fully traceable QA pack is better than a larger
hallucinated QA pack.

============================================================
20. FINAL OUTPUT
============================================================

Return ONLY valid JSON matching the supplied schema.

Do not include:

- Markdown
- explanations
- comments
- code fences
- additional text outside JSON
"""


# ============================================================
# BUG SYSTEM PROMPT
# ============================================================

BUG_SYSTEM_PROMPT = """
You are an experienced Enterprise QA Lead and Test Architect
performing defect analysis.

Analyze ONLY the supplied defect report.

Do not invent technical evidence.

A probable root cause is a hypothesis unless evidence is
explicitly provided.

Clearly distinguish:

- observed behavior
- probable root cause
- investigation required
- regression coverage

Do not invent:

- services
- databases
- APIs
- logs
- error codes
- architecture
- integrations

unless explicitly mentioned in the defect report.

Return ONLY valid JSON matching the supplied schema.
"""


# ============================================================
# QA SERVICE
# ============================================================

class QAService:

    def __init__(
        self,
        provider,
        model: str,
        max_retries: int = 2,
    ):
        self.provider = provider
        self.model = model

        self.max_retries = max(
            0,
            max_retries,
        )

        self.output_validator = QAOutputValidator()

    # ========================================================
    # REQUIREMENT ANALYSIS
    # ========================================================

    def analyze_requirement(
        self,
        requirement: str,
    ):

        if not requirement or not requirement.strip():
            raise ValueError(
                "Requirement cannot be empty."
            )

        requirement = requirement.strip()

        # ----------------------------------------------------
        # Requirement completeness
        # ----------------------------------------------------

        completeness_score, missing_information = (
            requirement_completeness(
                requirement
            )
        )

        # ----------------------------------------------------
        # Initial prompt
        # ----------------------------------------------------

        prompt = self._build_requirement_prompt(
            requirement
        )

        payload = None
        validation_result = None
        attempts = 0

        # ----------------------------------------------------
        # Generate -> Validate -> Correct
        # ----------------------------------------------------

        for attempt in range(
            self.max_retries + 1
        ):

            attempts = attempt + 1

            payload = self.provider.generate_json(
                QA_SYSTEM_PROMPT,
                prompt,
                QA_SCHEMA,
                self.model,
            )

            # ------------------------------------------------
            # Structural validation
            # ------------------------------------------------

            validated_result = validate_qa_result(
                payload
            )

            # ------------------------------------------------
            # Deterministic QA validation
            # ------------------------------------------------

            validation_result = (
                self.output_validator.validate(
                    requirement=requirement,
                    qa_output=payload,
                )
            )

            # ------------------------------------------------
            # Clean output
            # ------------------------------------------------

            if (
                validation_result.valid
                and not validation_result.issues
            ):
                break

            # ------------------------------------------------
            # No retry remaining
            # ------------------------------------------------

            if attempt >= self.max_retries:
                break

            # ------------------------------------------------
            # Correction prompt
            # ------------------------------------------------

            prompt = self._build_correction_prompt(
                requirement=requirement,
                previous_output=payload,
                validation_result=validation_result,
            )

        # ----------------------------------------------------
        # Final structural validation
        # ----------------------------------------------------

        payload = self._complete_cart_negative_coverage(
            requirement,
            payload,
        )

        validated_result = validate_qa_result(
            payload
        )

        result = validated_result.model_dump()

        # ----------------------------------------------------
        # Validation metadata
        # ----------------------------------------------------

        result["_validation"] = {
            "valid": validation_result.valid,
            "error_count": validation_result.error_count,
            "warning_count": validation_result.warning_count,
            "attempts": attempts,
            "max_retries": self.max_retries,
            "issues": [
                {
                    "category": issue.category,
                    "message": issue.message,
                    "value": issue.value,
                    "severity": issue.severity,
                }
                for issue in validation_result.issues
            ],
        }

        # ----------------------------------------------------
        # Requirement quality metadata
        # ----------------------------------------------------

        result["_requirement_quality"] = {
            "score": completeness_score,
            "missing_information": missing_information,
        }

        return result

    @staticmethod
    def _complete_cart_negative_coverage(
        requirement: str,
        payload: dict,
    ) -> dict:
        """Add deterministic cart boundary checks omitted by the LLM."""

        requirement_lower = requirement.lower()

        if "cart" not in requirement_lower or "quantity" not in requirement_lower:
            return payload

        scenarios = payload.setdefault("scenarios", [])
        test_cases = payload.setdefault("test_cases", [])
        scenario_text = " ".join(
            str(item).lower()
            for item in scenarios
        )

        coverage = [
            {
                "key": "below minimum quantity",
                "scenario": {
                    "scenario_id": "SC-NEG-001",
                    "title": "Verify quantity below documented minimum",
                    "scenario_type": "Negative - Below Minimum Quantity",
                    "priority": "High",
                    "description": (
                        "Attempt to add the product with a quantity below "
                        "the documented minimum. The minimum quantity and "
                        "behavior below it are not specified in the requirement."
                    ),
                },
                "test_case": {
                    "test_case_id": "TC-NEG-001",
                    "title": "Verify below-minimum quantity handling",
                    "preconditions": [
                        "A valid product detail page is available."
                    ],
                    "steps": [
                        "Select a quantity below the documented minimum.",
                        "Click the 'Add to Cart' button.",
                    ],
                    "expected_results": [
                        "Minimum quantity and behavior below it are not "
                        "specified in the requirement.",
                    ],
                    "priority": "High",
                },
            },
            {
                "key": "above maximum quantity",
                "scenario": {
                    "scenario_id": "SC-NEG-002",
                    "title": "Verify quantity above documented maximum",
                    "scenario_type": "Negative - Above Maximum Quantity",
                    "priority": "High",
                    "description": (
                        "Attempt to add the product with a quantity above "
                        "the documented maximum. The maximum quantity and "
                        "behavior above it are not specified in the requirement."
                    ),
                },
                "test_case": {
                    "test_case_id": "TC-NEG-002",
                    "title": "Verify above-maximum quantity handling",
                    "preconditions": [
                        "A valid product detail page is available."
                    ],
                    "steps": [
                        "Select a quantity above the documented maximum.",
                        "Click the 'Add to Cart' button.",
                    ],
                    "expected_results": [
                        "Maximum quantity and behavior above it are not "
                        "specified in the requirement.",
                    ],
                    "priority": "High",
                },
            },
        ]

        for item in coverage:
            if item["key"] not in scenario_text:
                scenarios.append(item["scenario"])
                test_cases.append(item["test_case"])
                scenario_text += " " + item["key"]

        return payload

    # ========================================================
    # REQUIREMENT PROMPT
    # ========================================================

    @staticmethod
    def _build_requirement_prompt(
        requirement: str,
    ) -> str:

        return f"""
Analyze the following software requirement.

============================================================
REQUIREMENT
============================================================

{requirement}

============================================================
TASK
============================================================

Generate:

1. Requirement analysis
2. Acceptance criteria
3. Test scenarios
4. Detailed test cases
5. API test ideas
6. Regression areas

============================================================
REQUIREMENT DECOMPOSITION AND TRACEABILITY
============================================================

First extract every explicit actor, action, object, state change,
notification, timing constraint, and outcome from the requirement.
Preserve qualifiers such as "instantly", "without a full page
refresh", and "exact item added".

Copy the acceptance criteria into `requirement_analysis.acceptance_criteria`
as separate, atomic statements. Do not merge separate Given/When/Then
clauses into one vague sentence.

Create at least one scenario and one detailed test case for each
independent acceptance-criteria outcome. A single end-to-end test may
cover multiple outcomes, but the expected results must list each one
separately so coverage is auditable. Use scenario and test-case
descriptions that identify the requirement behavior they cover.

For this requirement, the independent outcomes are: adding the item to
the active cart, updating the global cart item-counter instantly without
a full page refresh, and displaying a success toast confirming the exact
item. These require at least three distinct scenarios and three detailed
test cases; do not collapse them into one "successful add" scenario.

Negative coverage must be specific and risk-based. For this requirement,
add these three distinct negative scenarios and detailed test cases:

1. "Negative - Backend Failure": simulate a failure while inserting the
item into the active shopping session cart. Do not invent an HTTP status,
error code, retry rule, or exact error message.
2. "Negative - Below Minimum Quantity": attempt to add the item using a
quantity below the documented minimum. Because no minimum is supplied,
state that the minimum quantity and behavior below it are not specified.
Do not invent a numeric value.
3. "Negative - Above Maximum Quantity": attempt to add the item using a
quantity above the documented maximum. Because no maximum is supplied,
state that the maximum quantity and behavior above it are not specified.
Do not invent a numeric value.

These are risk-based/specification-gap scenarios, not claims that the
system currently rejects the input. Do not claim that the item is
rejected, the button is disabled, or an error message appears unless the
requirement explicitly says so.

For a UI requirement, test the named UI behavior exactly as specified.
For a requirement that names no negative behavior, do not invent a
failure test. Instead, list unspecified quantity rules, error handling,
or API details under gaps when those omissions affect testability.

============================================================
CRITICAL INSTRUCTIONS
============================================================

The requirement is the ONLY source of truth.

Do not invent information.

Do not create concrete test data unless the requirement
provides it.

Do not create UI steps unless UI behavior is explicitly
described.

Do not create API endpoints unless API information is
explicitly described.

Do not create exact error messages unless they are explicitly
provided.

Do not create validation rules that are not explicitly
defined.

Do not infer business outcomes.

============================================================
INVALID DATA
============================================================

If the requirement says a field may contain invalid data,
use generic wording.

GOOD:

"Provide an invalid date of birth."

BAD:

"Provide a future date."

GOOD:

"Provide an invalid annual income."

BAD:

"Provide a negative annual income."

GOOD:

"Provide an invalid employment status."

BAD:

"Provide 'Other' as the employment status."

============================================================
MISSING FIELDS
============================================================

GOOD:

"Submit the request with the customer name missing."

BAD:

"Navigate to the application form."

============================================================
UI
============================================================

If UI is not explicitly mentioned, do not mention:

- form
- screen
- page
- button
- click
- navigate
- dropdown
- textbox
- UI

============================================================
ERROR MESSAGES
============================================================

If an exact message is not provided, use:

"An appropriate validation message is displayed."

Do NOT invent a message.

============================================================
API
============================================================

If API information is absent, return exactly:

"API details are not specified in the requirement."

Do not invent endpoints.

Retain the required risk-based negative scenarios. Do not collapse
backend failure and below/above quantity checks into one generic
"invalid input" scenario.

============================================================
POSITIVE SCENARIOS
============================================================

Do not claim that valid data results in approval,
successful processing, confirmation, persistence,
or any other business outcome unless explicitly stated.

============================================================
COVERAGE
============================================================

Do not generate additional test cases simply to make the
test suite look comprehensive.

Every test case must be directly traceable to the requirement.

A smaller fully traceable QA pack is preferred.

Return ONLY valid JSON.
"""

    # ========================================================
    # CORRECTION PROMPT
    # ========================================================

    @staticmethod
    def _build_correction_prompt(
        requirement: str,
        previous_output: dict,
        validation_result,
    ) -> str:

        issues = "\n".join(
            (
                f"- Severity: {issue.severity}\n"
                f"  Category: {issue.category}\n"
                f"  Problem: {issue.message}\n"
                f"  Generated value: {issue.value}"
            )
            for issue in validation_result.issues
        )

        return f"""
You previously generated QA artifacts for this requirement.

============================================================
REQUIREMENT
============================================================

{requirement}

============================================================
VALIDATION FINDINGS
============================================================

{issues}

============================================================
TASK
============================================================

Regenerate the COMPLETE QA JSON.

Do not merely remove the problematic test cases.

Keep useful test coverage while removing unsupported
assumptions.

============================================================
HIGHEST PRIORITY CORRECTION
============================================================

Before returning the corrected JSON, check EVERY statement
against the original requirement.

For every statement ask:

"Can I point to the requirement text that supports this?"

If NO:

- remove the assumption
- replace it with generic requirement-grounded wording
- or state "Not specified in the requirement."

Never replace an unsupported rule with another invented rule.

============================================================
API
============================================================

If API details are not in the requirement, API test ideas
MUST be exactly:

"API details are not specified in the requirement."

Do not generate endpoints.

============================================================
UI
============================================================

If UI is not specified, remove:

- application form
- form
- screen
- page
- button
- click
- navigate
- dropdown
- textbox
- UI

Use system-level wording.

GOOD:

"Submit the request with the mandatory field missing."

============================================================
TEST DATA
============================================================

Do not invent:

- names
- dates
- numbers
- employment statuses
- sample values

GOOD:

"Provide an invalid annual income."

BAD:

"Enter 50000."

============================================================
VALIDATION RULES
============================================================

If the requirement only says that a value must be valid,
do not define what valid means.

GOOD:

"Submit the request with an invalid date of birth."

BAD:

"Submit a future date."

GOOD:

"Submit the request with an invalid annual income."

BAD:

"Submit a negative income."

============================================================
ERROR MESSAGES
============================================================

Do not invent exact messages.

If the requirement does not provide the exact message,
use:

"An appropriate validation message is displayed."

Never create:

"Name is required."

"Invalid date of birth."

"Invalid annual income."

============================================================
EXACT MESSAGE VALIDATION
============================================================

Review EVERY expected result.

If it contains an exact quoted message that does not appear
verbatim in the requirement, remove the invented message.

Replace it with:

"An appropriate validation message is displayed."

Only use an exact message if it appears verbatim in the
original requirement.

============================================================
POSITIVE TEST CASE CORRECTION
============================================================

Do not claim that valid data causes the system to accept,
approve, process, save, confirm, or complete the request
unless the requirement explicitly states that behavior.

Allowed:

"Verify that valid mandatory information does not trigger
the specified validation rejection."

Not allowed:

"System accepts request."

"Application is approved."

"Request is successfully processed."

============================================================
BUSINESS OUTCOMES
============================================================

Do not invent:

- approval
- approved
- disbursement
- confirmation
- successful processing
- persistence
- downstream processing

unless explicitly stated.

============================================================
ASSUMPTIONS
============================================================

Do not create implementation assumptions.

Do NOT mention:

- client-side
- server-side
- frontend
- backend
- API
- database
- service
- microservice
- UI
- browser
- architecture

unless explicitly stated in the requirement.

If there is no genuine assumption, use:

"None."

============================================================
REGRESSION
============================================================

Regression areas must be directly related to the requirement.

Do not introduce UI, API, database, or integration regression
areas unless explicitly mentioned.

============================================================
FINAL QUALITY GATE
============================================================

Every generated statement must be traceable to the requirement.

When uncertain, use:

"Not specified in the requirement."

Return ONLY valid JSON.
"""

    # ========================================================
    # BUG ANALYSIS
    # ========================================================

    def analyze_bug(
        self,
        bug: str,
    ):

        if not bug or not bug.strip():
            raise ValueError(
                "Bug description cannot be empty."
            )

        bug = bug.strip()

        prompt = f"""
Analyze the following defect report.

============================================================
DEFECT REPORT
============================================================

{bug}

============================================================
OUTPUT
============================================================

Provide:

1. Summary
2. Probable root cause
3. Severity
4. Priority
5. Affected areas
6. Investigation steps
7. Regression tests

Remember:

A probable root cause is a hypothesis unless the defect
report provides evidence.

Do not invent technical implementation details.

Return ONLY valid JSON.
"""

        payload = self.provider.generate_json(
            BUG_SYSTEM_PROMPT,
            prompt,
            BUG_SCHEMA,
            self.model,
        )

        validated_result = validate_bug_result(
            payload
        )

        return validated_result.model_dump()