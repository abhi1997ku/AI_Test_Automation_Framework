import re
from dataclasses import dataclass, field
from typing import Any

from app.models import QAAnalysisResult, BugAnalysis


# ============================================================
# Pydantic / Schema Validation
# ============================================================

def validate_qa_result(payload: dict) -> QAAnalysisResult:
    """Validate generated QA payload against the application model."""
    return QAAnalysisResult.model_validate(payload)


def validate_bug_result(payload: dict) -> BugAnalysis:
    """Validate generated bug-analysis payload."""
    return BugAnalysis.model_validate(payload)


# ============================================================
# Requirement Completeness
# ============================================================

def requirement_completeness(
    requirement: str,
) -> tuple[int, list[str]]:

    if not requirement or not requirement.strip():
        return 0, [
            "actor",
            "action",
            "expected outcome",
            "business rule",
            "error behavior",
        ]

    text = requirement.lower()

    actor_present = bool(
        re.search(
            r"\bas\s+(?:an?\s+)?[a-z][a-z -]*,",
            text,
        )
    ) or any(
        re.search(
            rf"\b{re.escape(actor)}\b",
            text,
        )
        for actor in [
            "user",
            "customer",
            "shopper",
            "admin",
            "administrator",
            "operator",
            "employee",
            "system",
        ]
    )

    checks = [
        (
            "actor",
            actor_present,
        ),
        (
            "action",
            any(
                x in text
                for x in [
                    "should",
                    "can",
                    "must",
                    "shall",
                    "allow",
                    "submit",
                    "create",
                    "update",
                    "delete",
                ]
            ),
        ),
        (
            "expected outcome",
            any(
                x in text
                for x in [
                    "success",
                    "result",
                    "display",
                    "submit",
                    "receive",
                    "return",
                    "reject",
                    "validation",
                    "add to cart",
                    "cart",
                    "update",
                    "toast",
                ]
            ),
        ),
        (
            "business rule",
            any(
                x in text
                for x in [
                    "if",
                    "when",
                    "must be",
                    "between",
                    "greater",
                    "less",
                    "equal",
                    "maximum",
                    "minimum",
                ]
            ),
        ),
        (
            "error behavior",
            any(
                x in text
                for x in [
                    "error",
                    "invalid",
                    "reject",
                    "fail",
                    "failure",
                    "validation",
                ]
            ),
        ),
    ]

    score = 0
    missing = []

    for label, present in checks:
        if present:
            score += 20
        else:
            missing.append(label)

    return score, missing


# ============================================================
# Validation Models
# ============================================================

@dataclass(frozen=True)
class ValidationIssue:
    category: str
    message: str
    value: str | None = None
    severity: str = "Warning"


@dataclass
class AIOutputValidationResult:

    valid: bool

    issues: list[ValidationIssue] = field(
        default_factory=list
    )

    @property
    def error_count(self) -> int:
        return sum(
            1
            for issue in self.issues
            if issue.severity.lower() == "error"
        )

    @property
    def warning_count(self) -> int:
        return sum(
            1
            for issue in self.issues
            if issue.severity.lower() == "warning"
        )


# ============================================================
# QA Output Validator
# ============================================================

class QAOutputValidator:
    """
    Deterministic quality-control layer for AI-generated
    QA artifacts.

    The LLM generates the QA content.

    This validator checks whether the generated content
    contains unsupported assumptions, invented test data,
    unsupported validation rules, UI assumptions, API
    hallucinations, or unsupported business outcomes.
    """

    # ========================================================
    # API
    # ========================================================

    API_PATTERNS = [
        r"\bapi\b",
        r"\bendpoint\b",
        r"\brest\b",
        r"\bhttp\b",
        r"\bget\s+/",
        r"\bpost\s+/",
        r"\bput\s+/",
        r"\bpatch\s+/",
        r"\bdelete\s+/",
    ]

    API_PLACEHOLDERS = {
        "api details are not specified in the requirement",
        "api details are not specified in the requirement.",
        "api details are not specified",
        "api information is not specified in the requirement",
        "api information is not specified",
    }

    # ========================================================
    # UI
    # ========================================================

    UI_PATTERNS = [
        r"\bapplication form\b",
        r"\bform\b",
        r"\bscreen\b",
        r"\bpage\b",
        r"\bbutton\b",
        r"\bclick(?:s|ed|ing)?\b",
        r"\bnavigate(?:s|d|ing)?\b",
        r"\bnavigation\b",
        r"\buser enters\b",
        r"\buser selects\b",
        r"\bcustomer enters\b",
        r"\bcustomer selects\b",
        r"\bdropdown\b",
        r"\btextbox\b",
        r"\bcheckbox\b",
        r"\bradio button\b",
        r"\bUI\b",
        r"\buser interface\b",
    ]

    # ========================================================
    # Unsupported business outcomes
    # ========================================================

    BUSINESS_OUTCOME_PATTERNS = [
        r"\bapproved\b",
        r"\bapproval\b",
        r"\bdisbursed\b",
        r"\bdisbursement\b",
        r"\bsuccessfully processed\b",
        r"\bprocessed successfully\b",
        r"\bsent downstream\b",
        r"\bsaved to database\b",
        r"\bpersisted\b",
        r"\bconfirmation message\b",
        r"\bsuccess message\b",
        r"\baccepted\b",
        r"\bsuccessfully submitted\b",
        r"\bsubmitted successfully\b",
        r"\bcompleted successfully\b",
    ]

    # ========================================================
    # Unsupported validation rules
    # ========================================================

    VALIDATION_RULE_PATTERNS = [
        r"\bfuture date\b",
        r"\bpast date\b",
        r"\bdate format\b",
        r"\bdate format is\b",
        r"\benum\b",
        r"\benumeration\b",
        r"\bpositive\b",
        r"\bnegative\b",
        r"\bnon[- ]?numeric\b",
        r"\bnumeric value\b",
        r"\bminimum\b",
        r"\bmaximum\b",
        r"\bmin(?:imum)? value\b",
        r"\bmax(?:imum)? value\b",
        r"\bboundary value\b",
        r"\bwithin range\b",
        r"\bout of range\b",
        r"\bage limit\b",
        r"\bminimum age\b",
        r"\bmaximum age\b",
    ]

    # ========================================================
    # Implementation assumptions
    # ========================================================

    IMPLEMENTATION_TERMS = [
        "client-side",
        "server-side",
        "database",
        "database table",
        "frontend",
        "backend",
        "microservice",
        "service layer",
        "api",
        "endpoint",
        "browser",
        "browser validation",
        "client validation",
        "server validation",
        "enum",
        "architecture",
    ]

    # ========================================================
    # Concrete test data
    # ========================================================

    DATE_PATTERN = (
        r"\b\d{4}-\d{2}-\d{2}"
        r"(?:T\d{2}:\d{2}:\d{2})?\b"
    )

    SLASH_DATE_PATTERN = (
        r"\b\d{1,2}/\d{1,2}/\d{2,4}\b"
    )

    QUOTED_VALUE_PATTERN = r"""['"]([^'"]+)['"]"""

    # Values that are normal labels rather than invented data.
    GENERIC_QUOTED_VALUES = {
        "high",
        "medium",
        "low",
        "positive",
        "negative",
        "boundary",
        "not specified",
        "not specified in the requirement",
        "none",
    }

    # ========================================================
    # Exact-message detection
    # ========================================================

    EXACT_MESSAGE_PATTERNS = [
        r"\bmessage\s*:\s*['\"]([^'\"]+)['\"]",
        r"\bmessage\s+['\"]([^'\"]+)['\"]",
        r"\berror\s+message\s*:\s*['\"]([^'\"]+)['\"]",
        r"\bvalidation\s+message\s*:\s*['\"]([^'\"]+)['\"]",
    ]

    # ========================================================
    # Public validation
    # ========================================================

    def validate(
        self,
        requirement: str,
        qa_output: dict[str, Any],
    ) -> AIOutputValidationResult:

        if not requirement or not requirement.strip():
            raise ValueError(
                "Requirement cannot be empty."
            )

        if not isinstance(qa_output, dict):
            raise ValueError(
                "QA output must be a dictionary."
            )

        issues: list[ValidationIssue] = []

        requirement_lower = requirement.lower()

        # ----------------------------------------------------
        # API
        # ----------------------------------------------------

        issues.extend(
            self._check_api_information(
                requirement_lower,
                qa_output,
            )
        )

        # ----------------------------------------------------
        # Test cases
        # ----------------------------------------------------

        issues.extend(
            self._check_test_cases(
                requirement,
                qa_output,
            )
        )

        # ----------------------------------------------------
        # Requirement analysis
        # ----------------------------------------------------

        issues.extend(
            self._check_requirement_analysis(
                requirement,
                qa_output,
            )
        )

        issues.extend(
            self._check_requirement_coverage(
                requirement,
                qa_output,
            )
        )

        # ----------------------------------------------------
        # Regression / business outcomes
        # ----------------------------------------------------

        issues.extend(
            self._check_business_outcomes(
                requirement_lower,
                qa_output,
            )
        )

        # ----------------------------------------------------
        # Exact messages
        # ----------------------------------------------------

        issues.extend(
            self._check_exact_messages(
                requirement,
                qa_output,
            )
        )

        # ----------------------------------------------------
        # Deduplicate
        # ----------------------------------------------------

        issues = self._deduplicate_issues(
            issues
        )

        return AIOutputValidationResult(
            valid=not any(
                issue.severity.lower() == "error"
                for issue in issues
            ),
            issues=issues,
        )

    # ========================================================
    # Requirement Coverage
    # ========================================================

    def _check_requirement_coverage(
        self,
        requirement: str,
        qa_output: dict[str, Any],
    ) -> list[ValidationIssue]:

        requirement_lower = requirement.lower()
        output_text = re.sub(
            r"[-_]",
            " ",
            str(qa_output).lower(),
        )
        required_behaviors = [
            ("quantity", "quantity"),
            ("add to cart", "add to cart"),
            ("cart icon", "cart icon"),
            ("item-counter", "item counter"),
            ("toast", "toast"),
            ("without a full page refresh", "full page refresh"),
            ("exact item added", "exact item added"),
        ]

        issues = [
            ValidationIssue(
                category="MISSING_REQUIREMENT_COVERAGE",
                message=(
                    "The generated QA pack does not explicitly cover "
                    "a behavior stated in the requirement."
                ),
                value=source_phrase,
                severity="Error",
            )
            for source_phrase, output_phrase in required_behaviors
            if source_phrase in requirement_lower
            and output_phrase.replace("-", " ") not in output_text
        ]

        explicit_outcomes = sum(
            phrase in requirement_lower
            for phrase in [
                "successfully added",
                "updates instantly",
                "toast notification",
            ]
        )
        scenario_count = len(
            qa_output.get("scenarios", [])
        )

        if explicit_outcomes > 1 and scenario_count < explicit_outcomes:
            issues.append(
                ValidationIssue(
                    category="INCOMPLETE_SCENARIO_COVERAGE",
                    message=(
                        "Generate at least one distinct scenario for "
                        "each independent acceptance-criteria outcome."
                    ),
                    value=(
                        f"expected at least {explicit_outcomes} scenarios; "
                        f"generated {scenario_count}"
                    ),
                    severity="Error",
                )
            )

        quantity_validation_unspecified = (
            "quantity" in requirement_lower
            and not any(
                term in requirement_lower
                for term in [
                    "invalid quantity",
                    "quantity must",
                    "minimum quantity",
                    "maximum quantity",
                    "quantity validation",
                ]
            )
        )

        if quantity_validation_unspecified:
            scenario_text = " ".join(
                str(scenario).lower()
                for scenario in qa_output.get("scenarios", [])
            )
            required_negative_checks = [
                "below minimum quantity",
                "above maximum quantity",
            ]
            if "cart" in requirement_lower:
                required_negative_checks.insert(
                    0,
                    "backend failure",
                )

            missing_negative_checks = [
                phrase
                for phrase in required_negative_checks
                if phrase not in scenario_text
            ]

            if missing_negative_checks:
                issues.append(
                    ValidationIssue(
                        category="INCOMPLETE_NEGATIVE_COVERAGE",
                        message=(
                            "Add specific risk-based negative scenarios for "
                            "backend failure and quantity boundaries without "
                            "inventing unsupported behavior."
                        ),
                        value=", ".join(missing_negative_checks),
                        severity="Error",
                    )
                )

        if (
            re.search(r"\b(given|when|then)\b", requirement_lower)
            and not qa_output.get("scenarios")
        ):
            issues.append(
                ValidationIssue(
                    category="MISSING_REQUIREMENT_COVERAGE",
                    message=(
                        "The requirement contains acceptance criteria, "
                        "but the generated QA pack contains no scenarios."
                    ),
                    value="scenarios",
                    severity="Error",
                )
            )

        return issues

    # ========================================================
    # API Validation
    # ========================================================

    def _check_api_information(
        self,
        requirement: str,
        qa_output: dict[str, Any],
    ) -> list[ValidationIssue]:

        issues = []

        api_information_present = any(
            re.search(
                pattern,
                requirement,
                re.IGNORECASE,
            )
            for pattern in self.API_PATTERNS
        )

        if api_information_present:
            return issues

        api_test_ideas = qa_output.get(
            "api_test_ideas",
            [],
        )

        if not api_test_ideas:
            return issues

        for idea in api_test_ideas:

            normalized = (
                str(idea)
                .strip()
                .lower()
            )

            if normalized in self.API_PLACEHOLDERS:
                continue

            issues.append(
                ValidationIssue(
                    category="API_HALLUCINATION",
                    message=(
                        "API test information was generated "
                        "even though the requirement does "
                        "not specify API details."
                    ),
                    value=str(idea),
                    severity="Error",
                )
            )

        return issues

    # ========================================================
    # Test Case Validation
    # ========================================================

    def _check_test_cases(
        self,
        requirement: str,
        qa_output: dict[str, Any],
    ) -> list[ValidationIssue]:

        issues = []

        requirement_lower = requirement.lower()

        test_cases = qa_output.get(
            "test_cases",
            [],
        )

        for test_case in test_cases:

            if not isinstance(
                test_case,
                dict,
            ):
                continue

            test_case_id = test_case.get(
                "test_case_id",
                "Unknown",
            )

            steps = test_case.get(
                "steps",
                [],
            )

            preconditions = test_case.get(
                "preconditions",
                [],
            )

            expected_results = test_case.get(
                "expected_results",
                [],
            )

            title = str(
                test_case.get(
                    "title",
                    "",
                )
            )

            test_case_text = " ".join(
                str(item)
                for item in (
                    [title]
                    + steps
                    + preconditions
                )
            )

            # ------------------------------------------------
            # UI assumptions
            # ------------------------------------------------

            ui_information_present = any(
                re.search(
                    pattern,
                    requirement_lower,
                    re.IGNORECASE,
                )
                for pattern in self.UI_PATTERNS
            )

            if not ui_information_present:

                for pattern in self.UI_PATTERNS:

                    matches = re.findall(
                        pattern,
                        test_case_text,
                        re.IGNORECASE,
                    )

                    for match in matches:

                        issues.append(
                            ValidationIssue(
                                category="UI_ASSUMPTION",
                                message=(
                                    "Test case contains UI behavior "
                                    "that is not specified in the requirement."
                                ),
                                value=match,
                                severity="Error",
                            )
                        )

            # ------------------------------------------------
            # Test data
            # ------------------------------------------------

            issues.extend(
                self._check_test_data(
                    requirement,
                    test_case_text,
                    test_case_id,
                )
            )

            # ------------------------------------------------
            # Unsupported validation rules
            # ------------------------------------------------

            issues.extend(
                self._check_validation_rules(
                    requirement,
                    test_case_text,
                    test_case_id,
                )
            )

            # ------------------------------------------------
            # Expected results
            # ------------------------------------------------

            expected_text = " ".join(
                str(item)
                for item in expected_results
            )

            issues.extend(
                self._check_expected_results(
                    requirement,
                    expected_text,
                    test_case_id,
                )
            )

        return issues

    # ========================================================
    # Test Data Validation
    # ========================================================

    def _check_test_data(
        self,
        requirement: str,
        generated_text: str,
        test_case_id: str,
    ) -> list[ValidationIssue]:

        issues = []

        # ----------------------------------------------------
        # Dates
        # ----------------------------------------------------

        requirement_dates = set(
            re.findall(
                self.DATE_PATTERN,
                requirement,
                re.IGNORECASE,
            )
        )

        requirement_slash_dates = set(
            re.findall(
                self.SLASH_DATE_PATTERN,
                requirement,
                re.IGNORECASE,
            )
        )

        generated_dates = set(
            re.findall(
                self.DATE_PATTERN,
                generated_text,
                re.IGNORECASE,
            )
        )

        generated_slash_dates = set(
            re.findall(
                self.SLASH_DATE_PATTERN,
                generated_text,
                re.IGNORECASE,
            )
        )

        for date_value in generated_dates:

            if date_value not in requirement_dates:

                issues.append(
                    ValidationIssue(
                        category="INVENTED_TEST_DATA",
                        message=(
                            "Test case contains a date that "
                            "was not provided in the requirement."
                        ),
                        value=(
                            f"{test_case_id}: "
                            f"{date_value}"
                        ),
                        severity="Error",
                    )
                )

        for date_value in generated_slash_dates:

            if date_value not in requirement_slash_dates:

                issues.append(
                    ValidationIssue(
                        category="INVENTED_TEST_DATA",
                        message=(
                            "Test case contains a date that "
                            "was not provided in the requirement."
                        ),
                        value=(
                            f"{test_case_id}: "
                            f"{date_value}"
                        ),
                        severity="Error",
                    )
                )

        # ----------------------------------------------------
        # Quoted values
        # ----------------------------------------------------

        quoted_values = re.findall(
            self.QUOTED_VALUE_PATTERN,
            generated_text,
        )

        requirement_quoted_values = {
            value.lower().strip()
            for value in re.findall(
                self.QUOTED_VALUE_PATTERN,
                requirement,
            )
        }

        for value in quoted_values:

            normalized = (
                value.lower()
                .strip()
            )

            if normalized in requirement_quoted_values:
                continue

            if normalized in self.GENERIC_QUOTED_VALUES:
                continue

            # ------------------------------------------------
            # Do not flag normal prose quotation.
            # Flag likely concrete test values.
            # ------------------------------------------------

            looks_like_test_data = (
                bool(
                    re.fullmatch(
                        r"-?\d+(?:\.\d+)?",
                        normalized,
                    )
                )
                or normalized in {
                    "abc",
                    "unknown",
                    "john",
                    "john doe",
                    "doe",
                    "other",
                    "not applicable",
                    "null",
                    "true",
                    "false",
                    "test",
                }
            )

            if looks_like_test_data:

                issues.append(
                    ValidationIssue(
                        category="INVENTED_TEST_DATA",
                        message=(
                            "Test case contains a concrete "
                            "test value that was not provided "
                            "in the requirement."
                        ),
                        value=(
                            f"{test_case_id}: "
                            f"{value}"
                        ),
                        severity="Error",
                    )
                )

        # ----------------------------------------------------
        # Unquoted obvious concrete values
        # ----------------------------------------------------

        # Example:
        # annual income 50000
        # age 25
        # amount 1000
        #
        # Only flag values when they are attached to a
        # domain/test-data keyword.

        numeric_patterns = [
            r"\bincome\s*[:=]?\s*(-?\d+(?:\.\d+)?)",
            r"\bage\s*[:=]?\s*(\d+)",
            r"\bamount\s*[:=]?\s*(-?\d+(?:\.\d+)?)",
            r"\bsalary\s*[:=]?\s*(-?\d+(?:\.\d+)?)",
        ]

        requirement_numbers = set(
            re.findall(
                r"\b\d+(?:\.\d+)?\b",
                requirement,
            )
        )

        for pattern in numeric_patterns:

            for value in re.findall(
                pattern,
                generated_text,
                re.IGNORECASE,
            ):

                if value not in requirement_numbers:

                    issues.append(
                        ValidationIssue(
                            category="INVENTED_TEST_DATA",
                            message=(
                                "Test case contains a numeric "
                                "test value that was not provided "
                                "in the requirement."
                            ),
                            value=(
                                f"{test_case_id}: "
                                f"{value}"
                            ),
                            severity="Error",
                        )
                    )

        return issues

    # ========================================================
    # Validation Rules
    # ========================================================

    def _check_validation_rules(
        self,
        requirement: str,
        generated_text: str,
        test_case_id: str,
    ) -> list[ValidationIssue]:

        issues = []

        requirement_lower = requirement.lower()

        for pattern in self.VALIDATION_RULE_PATTERNS:

            matches = re.findall(
                pattern,
                generated_text,
                re.IGNORECASE,
            )

            for match in matches:

                if match.lower() not in requirement_lower:

                    issues.append(
                        ValidationIssue(
                            category="UNSUPPORTED_VALIDATION_RULE",
                            message=(
                                "The test case introduces a "
                                "validation rule that is not "
                                "defined in the requirement."
                            ),
                            value=(
                                f"{test_case_id}: "
                                f"{match}"
                            ),
                            severity="Error",
                        )
                    )

        return issues

    # ========================================================
    # Expected Results
    # ========================================================

    def _check_expected_results(
        self,
        requirement: str,
        generated_text: str,
        test_case_id: str,
    ) -> list[ValidationIssue]:

        issues = []

        requirement_lower = requirement.lower()
        generated_lower = generated_text.lower()

        unsupported_outcomes = [
            "approved",
            "approval",
            "disbursed",
            "disbursement",
            "successfully processed",
            "processed successfully",
            "confirmation message",
            "success message",
            "saved to database",
            "persisted",
            "accepted",
            "successfully submitted",
            "submitted successfully",
            "completed successfully",
        ]

        for outcome in unsupported_outcomes:

            if outcome in generated_lower:

                if outcome not in requirement_lower:

                    issues.append(
                        ValidationIssue(
                            category="UNSUPPORTED_BUSINESS_OUTCOME",
                            message=(
                                "Expected result contains a "
                                "business outcome that is not "
                                "explicitly supported by the requirement."
                            ),
                            value=(
                                f"{test_case_id}: "
                                f"{outcome}"
                            ),
                            severity="Error",
                        )
                    )

        return issues

    # ========================================================
    # Exact Error / Validation Messages
    # ========================================================

    def _check_exact_messages(
        self,
        requirement: str,
        qa_output: dict[str, Any],
    ) -> list[ValidationIssue]:

        issues = []

        requirement_lower = requirement.lower()

        test_cases = qa_output.get(
            "test_cases",
            [],
        )

        for test_case in test_cases:

            if not isinstance(
                test_case,
                dict,
            ):
                continue

            test_case_id = test_case.get(
                "test_case_id",
                "Unknown",
            )

            expected_results = test_case.get(
                "expected_results",
                [],
            )

            for expected in expected_results:

                text = str(expected)

                for pattern in self.EXACT_MESSAGE_PATTERNS:

                    matches = re.findall(
                        pattern,
                        text,
                        re.IGNORECASE,
                    )

                    for message in matches:

                        normalized = (
                            message
                            .strip()
                            .lower()
                        )

                        if normalized not in requirement_lower:

                            issues.append(
                                ValidationIssue(
                                    category="INVENTED_ERROR_MESSAGE",
                                    message=(
                                        "The test case contains an "
                                        "exact validation/error message "
                                        "that was not provided in the requirement."
                                    ),
                                    value=(
                                        f"{test_case_id}: "
                                        f"{message}"
                                    ),
                                    severity="Error",
                                )
                            )

        return issues

    # ========================================================
    # Requirement Analysis
    # ========================================================

    def _check_requirement_analysis(
        self,
        requirement: str,
        qa_output: dict[str, Any],
    ) -> list[ValidationIssue]:

        issues = []

        analysis = qa_output.get(
            "requirement_analysis",
            {},
        )

        if not isinstance(
            analysis,
            dict,
        ):
            return issues

        requirement_lower = requirement.lower()

        # ----------------------------------------------------
        # Assumptions
        # ----------------------------------------------------

        assumptions = analysis.get(
            "assumptions",
            [],
        )

        for assumption in assumptions:

            if not isinstance(
                assumption,
                str,
            ):
                continue

            lowered = assumption.lower()

            # Explicit uncertainty is acceptable.
            uncertainty_terms = [
                "not specified",
                "not defined",
                "not provided",
                "not mentioned",
                "unclear",
                "unknown",
            ]

            if any(
                term in lowered
                for term in uncertainty_terms
            ):
                continue

            for term in self.IMPLEMENTATION_TERMS:

                if (
                    term in lowered
                    and term not in requirement_lower
                ):

                    issues.append(
                        ValidationIssue(
                            category="UNSUPPORTED_ASSUMPTION",
                            message=(
                                "The requirement analysis contains "
                                "an implementation assumption that "
                                "is not supported by the requirement."
                            ),
                            value=term,
                            severity="Warning",
                        )
                    )

        # ----------------------------------------------------
        # Risks
        # ----------------------------------------------------

        risks = analysis.get(
            "risks",
            [],
        )

        for risk in risks:

            if not isinstance(
                risk,
                str,
            ):
                continue

            lowered = risk.lower()

            for outcome in [
                "approval",
                "approved",
                "disbursement",
                "disbursed",
                "saved to database",
                "persisted",
            ]:

                if (
                    outcome in lowered
                    and outcome not in requirement_lower
                ):

                    issues.append(
                        ValidationIssue(
                            category="UNSUPPORTED_BUSINESS_OUTCOME",
                            message=(
                                "Risk statement contains a business "
                                "outcome that is not supported by "
                                "the requirement."
                            ),
                            value=outcome,
                            severity="Error",
                        )
                    )

        return issues

    # ========================================================
    # Regression / Business Outcomes
    # ========================================================

    def _check_business_outcomes(
        self,
        requirement: str,
        qa_output: dict[str, Any],
    ) -> list[ValidationIssue]:

        issues = []

        regression_areas = qa_output.get(
            "regression_areas",
            [],
        )

        generated_text = (
            self._flatten_output(
                regression_areas
            )
            .lower()
        )

        for pattern in self.BUSINESS_OUTCOME_PATTERNS:

            matches = re.findall(
                pattern,
                generated_text,
                re.IGNORECASE,
            )

            for match in matches:

                if match.lower() not in requirement:

                    issues.append(
                        ValidationIssue(
                            category="UNSUPPORTED_BUSINESS_OUTCOME",
                            message=(
                                "Generated business behavior "
                                "is not supported by the requirement."
                            ),
                            value=match,
                            severity="Error",
                        )
                    )

        return issues

    # ========================================================
    # Deduplication
    # ========================================================

    @staticmethod
    def _deduplicate_issues(
        issues: list[ValidationIssue],
    ) -> list[ValidationIssue]:

        seen = set()
        unique = []

        for issue in issues:

            key = (
                issue.category.lower(),
                issue.message.lower(),
                (issue.value or "").lower(),
                issue.severity.lower(),
            )

            if key in seen:
                continue

            seen.add(key)
            unique.append(issue)

        return unique

    # ========================================================
    # Utility
    # ========================================================

    @staticmethod
    def _flatten_output(
        value: Any,
    ) -> str:

        if isinstance(
            value,
            dict,
        ):
            return " ".join(
                QAOutputValidator._flatten_output(
                    item
                )
                for item in value.values()
            )

        if isinstance(
            value,
            list,
        ):
            return " ".join(
                QAOutputValidator._flatten_output(
                    item
                )
                for item in value
            )

        return str(value)