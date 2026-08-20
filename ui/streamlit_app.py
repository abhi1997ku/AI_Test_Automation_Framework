import json
import streamlit as st

from app.config import get_settings
from app.factory import create_qa_service


# ============================================================
# Page Configuration
# ============================================================

st.set_page_config(
    page_title="AI QA Assistant",
    page_icon="🧪",
    layout="wide",
)

st.title("🧪 AI QA Assistant")

st.caption(
    "Requirement analysis, test design and defect analysis "
    "with configurable LLM providers."
)


# ============================================================
# Configuration
# ============================================================

settings = get_settings()

st.sidebar.header("Configuration")

st.sidebar.write(
    f"Provider: `{settings.llm_provider}`"
)

st.sidebar.write(
    f"Model: `{settings.llm_model}`"
)


# ============================================================
# Tabs
# ============================================================

tab1, tab2 = st.tabs(
    [
        "Requirement → QA Pack",
        "Bug → RCA",
    ]
)


# ============================================================
# Requirement → QA Pack
# ============================================================

with tab1:

    requirement = st.text_area(
        "Requirement / User Story",
        height=220,
        placeholder=(
            "Example: Customer can submit a personal-loan "
            "application after income and credit-score validation."
        ),
    )

    if st.button(
        "Generate QA Pack",
        type="primary",
    ):

        if not requirement.strip():

            st.warning(
                "Enter a requirement first."
            )

        else:

            try:

                with st.spinner(
                    "Generating QA artifacts..."
                ):

                    service = create_qa_service()

                    result = service.analyze_requirement(
                        requirement
                    )

                # ==================================================
                # Requirement Quality
                # ==================================================

                requirement_quality = result.get(
                    "_requirement_quality"
                )

                if requirement_quality:

                    st.subheader(
                        "📋 Requirement Quality"
                    )

                    score = requirement_quality.get(
                        "score",
                        0,
                    )

                    missing_information = requirement_quality.get(
                        "missing_information",
                        [],
                    )

                    col1, col2 = st.columns(2)

                    with col1:

                        st.metric(
                            "Completeness Score",
                            f"{score}%",
                        )

                    with col2:

                        if score >= 80:

                            st.success(
                                "Requirement appears reasonably complete."
                            )

                        elif score >= 60:

                            st.warning(
                                "Requirement has some missing information."
                            )

                        else:

                            st.error(
                                "Requirement needs more detail."
                            )

                    if missing_information:

                        st.warning(
                            "Missing / unclear information:"
                        )

                        for item in missing_information:

                            st.write(
                                f"- {item}"
                            )

                # ==================================================
                # AI Output Validation
                # ==================================================

                validation = result.get(
                    "_validation"
                )

                if validation:

                    st.subheader(
                        "🛡️ AI Output Validation"
                    )

                    valid = validation.get(
                        "valid",
                        True,
                    )

                    error_count = validation.get(
                        "error_count",
                        0,
                    )

                    warning_count = validation.get(
                        "warning_count",
                        0,
                    )

                    col1, col2, col3 = st.columns(3)

                    # --------------------------------------------------
                    # Validation status
                    # --------------------------------------------------

                    with col1:

                        if (
                            valid
                            and error_count == 0
                            and warning_count == 0
                        ):

                            st.success(
                                "Validation Status: PASS"
                            )

                        elif error_count > 0:

                            st.error(
                                "Validation Status: REVIEW REQUIRED"
                            )

                        else:

                            st.warning(
                                "Validation Status: REVIEW REQUIRED"
                            )

                    # --------------------------------------------------
                    # Error count
                    # --------------------------------------------------

                    with col2:

                        st.metric(
                            "Errors",
                            error_count,
                        )

                    # --------------------------------------------------
                    # Warning count
                    # --------------------------------------------------

                    with col3:

                        st.metric(
                            "Warnings",
                            warning_count,
                        )

                    # --------------------------------------------------
                    # Detected issues
                    # --------------------------------------------------

                    issues = validation.get(
                        "issues",
                        [],
                    )

                    if issues:

                        st.markdown(
                            "#### Detected Issues"
                        )

                        for issue in issues:

                            severity = issue.get(
                                "severity",
                                "Warning",
                            )

                            category = issue.get(
                                "category",
                                "Unknown",
                            )

                            message = issue.get(
                                "message",
                                "",
                            )

                            value = issue.get(
                                "value"
                            )

                            if severity.lower() == "error":

                                st.error(
                                    f"🔴 **{category}** — {message}"
                                )

                            else:

                                st.warning(
                                    f"🟡 **{category}** — {message}"
                                )

                            if value:

                                st.caption(
                                    f"Generated value: `{value}`"
                                )

                    else:

                        st.success(
                            "No unsupported claims detected."
                        )

                    st.info(
                        "The validator does not modify the AI output. "
                        "It flags unsupported content for QA review."
                    )

                # ==================================================
                # Requirement Analysis
                # ==================================================

                st.subheader(
                    "Requirement Analysis"
                )

                st.json(
                    result.get(
                        "requirement_analysis",
                        {},
                    )
                )

                # ==================================================
                # Test Scenarios
                # ==================================================

                st.subheader(
                    "Test Scenarios"
                )

                scenarios = result.get(
                    "scenarios",
                    [],
                )

                if scenarios:

                    st.dataframe(
                        scenarios,
                        use_container_width=True,
                    )

                else:

                    st.info(
                        "No test scenarios generated."
                    )

                # ==================================================
                # Test Cases
                # ==================================================

                st.subheader(
                    "Test Cases"
                )

                test_cases = result.get(
                    "test_cases",
                    [],
                )

                if test_cases:

                    st.json(
                        test_cases
                    )

                else:

                    st.info(
                        "No test cases generated."
                    )

                # ==================================================
                # API Test Ideas
                # ==================================================

                st.subheader(
                    "API Test Ideas"
                )

                api_test_ideas = result.get(
                    "api_test_ideas",
                    [],
                )

                st.write(
                    api_test_ideas
                )

                # ==================================================
                # Regression Areas
                # ==================================================

                st.subheader(
                    "Regression Areas"
                )

                regression_areas = result.get(
                    "regression_areas",
                    [],
                )

                st.write(
                    regression_areas
                )

                # ==================================================
                # Download QA Analysis
                # ==================================================

                st.download_button(
                    "Download JSON",
                    json.dumps(
                        result,
                        indent=2,
                    ),
                    "qa_analysis.json",
                    "application/json",
                )

            except Exception as exc:

                st.error(
                    f"Unable to generate QA artifacts: {exc}"
                )


# ============================================================
# Bug → RCA
# ============================================================

with tab2:

    bug = st.text_area(
        "Defect / Bug Description",
        height=220,
        placeholder=(
            "Example: Loan submission returns 500 when "
            "customer has a valid PAN but missing optional field X."
        ),
    )

    if st.button(
        "Analyze Bug"
    ):

        if not bug.strip():

            st.warning(
                "Enter a bug description first."
            )

        else:

            try:

                with st.spinner(
                    "Analyzing defect..."
                ):

                    service = create_qa_service()

                    result = service.analyze_bug(
                        bug
                    )

                # ==================================================
                # Bug Analysis
                # ==================================================

                st.subheader(
                    "Bug Analysis / RCA"
                )

                st.json(
                    result
                )

                # ==================================================
                # Download RCA
                # ==================================================

                st.download_button(
                    "Download RCA JSON",
                    json.dumps(
                        result,
                        indent=2,
                    ),
                    "bug_analysis.json",
                    "application/json",
                )

            except Exception as exc:

                st.error(
                    f"Unable to analyze defect: {exc}"
                )