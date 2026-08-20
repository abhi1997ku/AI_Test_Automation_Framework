from app.llm.providers import DemoProvider
from app.llm.schemas import QA_SCHEMA

def test_demo_provider_returns_structured_qa():
    result = DemoProvider().generate_json("", "Analyze this requirement", QA_SCHEMA, "demo")
    assert "requirement_analysis" in result
    assert "test_cases" in result
