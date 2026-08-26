import json

import streamlit as st

from app.config import get_settings
from app.file_io import export_result, extract_requirement
from app.factory import create_qa_service


# ============================================================
# Page Configuration
# ============================================================

st.set_page_config(
    page_title="AI Quality Engineering Platform",
    page_icon="🧪",
    layout="wide",
)

st.title("🧪 AI Quality Engineering Platform")

st.caption(
    "Requirement analysis, test design and defect analysis "
    "with configurable LLM providers."
)


# ============================================================
# Configuration
# ============================================================

settings = get_settings()

st.sidebar.header("Configuration")


# ------------------------------------------------------------
# Provider Selection
# ------------------------------------------------------------

provider_options = [
    "Ollama",
    "Gemini",
    "OpenAI",
    "Azure OpenAI",
    "Demo",
]

provider_display = st.sidebar.selectbox(
    "LLM Provider",
    provider_options,
    index=(
        provider_options.index(
            settings.llm_provider.title()
            if settings.llm_provider.lower() != "azure"
            else "Azure OpenAI"
        )
        if (
            settings.llm_provider.lower() in [
                "ollama",
                "gemini",
                "openai",
                "azure",
                "demo",
            ]
        )
        else 0
    ),
)

provider_map = {
    "Ollama": "ollama",
    "Gemini": "gemini",
    "OpenAI": "openai",
    "Azure OpenAI": "azure",
    "Demo": "demo",
}

selected_provider = provider_map[
    provider_display
]


# ------------------------------------------------------------
# Model Selection
# ------------------------------------------------------------

if selected_provider == "ollama":

    model_options = [
        "qwen3:1.7b",
    ]

    default_model = "qwen3:1.7b"

elif selected_provider == "gemini":

    model_options = [
        settings.gemini_model,
    ]

    default_model = settings.gemini_model

elif selected_provider == "openai":

    model_options = [
        settings.llm_model,
    ]

    default_model = settings.llm_model

elif selected_provider == "azure":

    azure_model = (
        settings.azure_openai_deployment
        or settings.llm_model
    )

    model_options = [
        azure_model,
    ]

    default_model = azure_model

else:

    model_options = [
        "demo",
    ]

    default_model = "demo"


selected_model = st.sidebar.selectbox(
    "Model",
    model_options,
    index=model_options.index(default_model),
)


# ------------------------------------------------------------
# Current Selection
# ------------------------------------------------------------

st.sidebar.divider()

st.sidebar.write(
    f"Provider: `{selected_provider}`"
)

st.sidebar.write(
    f"Model: `{selected_model}`"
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

    uploaded_requirement = st.file_uploader(
        "Or upload a requirement file",
        type=["pdf", "txt", "md", "xlsx", "xlsm"],
        key="requirement_upload",
    )

    output_format = st.selectbox(
        "Output format",
        ["TXT", "XLSX", "PDF", "JSON"],
        key="requirement_output_format",
    )

    if st.button(
        "Generate QA Pack",
        type="primary",
    ):

        try:
            if uploaded_requirement:
                requirement = extract_requirement(uploaded_requirement)

            if not requirement.strip():
                st.warning(
                    "Enter a requirement first."
                )
                st.stop()

            else:

                with st.spinner(
                    f"Generating QA artifacts using "
                    f"{provider_display} / {selected_model}..."
                ):

                    service = create_qa_service(
                        provider_name=selected_provider,
                        model_name=selected_model,
                    )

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

                    missing_information = (
                        requirement_quality.get(
                            "missing_information",
                            [],
                        )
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

                    with col1:

                        if valid:

                            st.success(
                                "Validation Status: PASS"
                            )

                        else:

                            st.error(
                                "Validation Status: REVIEW REQUIRED"
                            )

                    with col2:

                        st.metric(
                            "Errors",
                            error_count,
                        )

                    with col3:

                        st.metric(
                            "Warnings",
                            warning_count,
                        )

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

                            if (
                                severity.lower()
                                == "error"
                            ):

                                st.error(
                                    f"🔴 **{category}** — "
                                    f"{message}"
                                )

                            else:

                                st.warning(
                                    f"🟡 **{category}** — "
                                    f"{message}"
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
                # Download
                # ==================================================

                download_data, download_name, download_mime = export_result(
                    result,
                    output_format,
                )

                st.download_button(
                    f"Download {output_format}",
                    download_data,
                    download_name,
                    download_mime,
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
                    f"Analyzing defect using "
                    f"{provider_display} / {selected_model}..."
                ):

                    service = create_qa_service(
                        provider_name=selected_provider,
                        model_name=selected_model,
                    )

                    result = service.analyze_bug(
                        bug
                    )

                st.subheader(
                    "Bug Analysis / RCA"
                )

                st.json(
                    result
                )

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