from app.models import QAAnalysisResult, BugAnalysis

def validate_qa_result(payload: dict) -> QAAnalysisResult:
    return QAAnalysisResult.model_validate(payload)

def validate_bug_result(payload: dict) -> BugAnalysis:
    return BugAnalysis.model_validate(payload)

def requirement_completeness(requirement: str) -> tuple[int, list[str]]:
    text = requirement.lower()
    score = 0
    missing = []
    checks = [
        ("actor", any(x in text for x in ["user", "customer", "admin", "system"])),
        ("action", any(x in text for x in ["should", "can", "must", "shall", "allow"])),
        ("expected outcome", any(x in text for x in ["success", "result", "display", "submit", "receive"])),
        ("business rule", any(x in text for x in ["if", "when", "must be", "between", "greater", "less"])),
        ("error behavior", any(x in text for x in ["error", "invalid", "reject", "fail"])),
    ]
    for label, present in checks:
        if present:
            score += 20
        else:
            missing.append(label)
    return score, missing
