from app.models import RequirementAnalysis, QAAnalysisResult

def test_requirement_analysis_defaults():
    item = RequirementAnalysis(summary="x")
    assert item.gaps == []
    assert item.risks == []

def test_qa_result_defaults():
    item = QAAnalysisResult(requirement_analysis=RequirementAnalysis(summary="x"))
    assert item.scenarios == []
    assert item.test_cases == []
