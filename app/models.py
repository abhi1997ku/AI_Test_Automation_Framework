from pydantic import BaseModel, Field

class RequirementAnalysis(BaseModel):
    summary: str
    assumptions: list[str] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)
    acceptance_criteria: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)

class TestScenario(BaseModel):
    scenario_id: str
    title: str
    scenario_type: str
    priority: str
    description: str

class TestCase(BaseModel):
    test_case_id: str
    title: str
    preconditions: list[str] = Field(default_factory=list)
    steps: list[str] = Field(default_factory=list)
    expected_results: list[str] = Field(default_factory=list)
    priority: str

class QAAnalysisResult(BaseModel):
    requirement_analysis: RequirementAnalysis
    scenarios: list[TestScenario] = Field(default_factory=list)
    test_cases: list[TestCase] = Field(default_factory=list)
    api_test_ideas: list[str] = Field(default_factory=list)
    regression_areas: list[str] = Field(default_factory=list)

class BugAnalysis(BaseModel):
    summary: str
    probable_root_cause: str
    severity: str
    priority: str
    affected_areas: list[str] = Field(default_factory=list)
    investigation_steps: list[str] = Field(default_factory=list)
    regression_tests: list[str] = Field(default_factory=list)
