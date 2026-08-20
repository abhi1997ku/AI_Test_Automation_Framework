import json
import streamlit as st
from app.config import get_settings
from app.factory import create_qa_service

st.set_page_config(page_title="AI QA Assistant", page_icon="🧪", layout="wide")
st.title("🧪 AI QA Assistant")
st.caption("Requirement analysis, test design and defect analysis with configurable LLM providers.")

settings = get_settings()
st.sidebar.header("Configuration")
st.sidebar.write(f"Provider: `{settings.llm_provider}`")
st.sidebar.write(f"Model: `{settings.llm_model}`")

tab1, tab2 = st.tabs(["Requirement → QA Pack", "Bug → RCA"])

with tab1:
    requirement = st.text_area(
        "Requirement / User Story", height=220,
        placeholder="Example: Customer can submit a personal-loan application after income and credit-score validation."
    )
    if st.button("Generate QA Pack", type="primary"):
        if not requirement.strip():
            st.warning("Enter a requirement first.")
        else:
            try:
                with st.spinner("Generating QA artifacts..."):
                    result = create_qa_service().analyze_requirement(requirement)
                st.subheader("Requirement Analysis")
                st.json(result["requirement_analysis"])
                st.subheader("Test Scenarios")
                st.dataframe(result["scenarios"], use_container_width=True)
                st.subheader("Test Cases")
                st.json(result["test_cases"])
                st.subheader("API Test Ideas")
                st.write(result["api_test_ideas"])
                st.subheader("Regression Areas")
                st.write(result["regression_areas"])
                st.download_button("Download JSON", json.dumps(result, indent=2),
                    "qa_analysis.json", "application/json")
            except Exception as exc:
                st.error(str(exc))

with tab2:
    bug = st.text_area(
        "Defect / Bug Description", height=220,
        placeholder="Example: Loan submission returns 500 when customer has a valid PAN but missing optional field X."
    )
    if st.button("Analyze Bug"):
        if not bug.strip():
            st.warning("Enter a bug description first.")
        else:
            try:
                with st.spinner("Analyzing defect..."):
                    result = create_qa_service().analyze_bug(bug)
                st.json(result)
                st.download_button("Download RCA JSON", json.dumps(result, indent=2),
                    "bug_analysis.json", "application/json")
            except Exception as exc:
                st.error(str(exc))
