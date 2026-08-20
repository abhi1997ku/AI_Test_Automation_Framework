from app.llm.schemas import QA_SCHEMA, BUG_SCHEMA

SYSTEM_PROMPT = (
    "You are an enterprise QA Lead. Produce practical, testable QA artifacts. "
    "Do not invent unavailable system facts. Clearly identify assumptions and gaps. "
    "Prefer positive, negative, boundary, security, data-integrity, integration and regression thinking. "
    "Return only the requested structured JSON."
)

class QAService:
    def __init__(self, provider, model: str):
        self.provider = provider
        self.model = model

    def analyze_requirement(self, requirement: str):
        prompt = f"""Analyze this software requirement:
{requirement}

Generate requirement analysis, acceptance criteria, comprehensive test scenarios,
detailed test cases, API test ideas when applicable, and regression areas."""
        return self.provider.generate_json(SYSTEM_PROMPT, prompt, QA_SCHEMA, self.model)

    def analyze_bug(self, bug: str):
        prompt = f"""Analyze this defect report:
{bug}

Provide a probable root cause, severity/priority, affected areas,
investigation steps, and regression tests. State uncertainty where appropriate."""
        return self.provider.generate_json(SYSTEM_PROMPT, prompt, BUG_SCHEMA, self.model)
