import json

from app.llm.base import LLMProvider


class DemoProvider(LLMProvider):
    """Offline provider for local UI/testing without an API key."""

    def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        schema: dict,
        model: str,
    ) -> dict:

        if "defect report" in user_prompt.lower():
            return {
                "summary": "Demo defect analysis for local UI testing.",
                "probable_root_cause": (
                    "Potential validation or service-layer handling issue; "
                    "verify logs and recent changes."
                ),
                "severity": "Medium",
                "priority": "P2",
                "affected_areas": [
                    "Validation",
                    "Service layer",
                ],
                "investigation_steps": [
                    "Check application logs",
                    "Reproduce with the same input",
                    "Review recent code changes",
                ],
                "regression_tests": [
                    "Valid input flow",
                    "Invalid input flow",
                    "Boundary-value validation",
                ],
            }

        return {
            "requirement_analysis": {
                "summary": (
                    "Demo requirement analysis. Configure an approved "
                    "LLM provider for real AI analysis."
                ),
                "assumptions": [
                    "Business rules are not fully specified in the demo requirement."
                ],
                "gaps": [
                    "Detailed validation rules",
                    "Error behavior",
                    "Boundary rules",
                ],
                "acceptance_criteria": [
                    "Valid users can complete the requested action.",
                    "Invalid inputs are rejected with an appropriate message.",
                ],
                "risks": [
                    "Incomplete business rules may cause missing test coverage."
                ],
            },
            "scenarios": [
                {
                    "scenario_id": "SC-001",
                    "title": "Successful valid flow",
                    "scenario_type": "Positive",
                    "priority": "High",
                    "description": (
                        "Verify the primary business flow with valid data."
                    ),
                },
                {
                    "scenario_id": "SC-002",
                    "title": "Invalid input",
                    "scenario_type": "Negative",
                    "priority": "High",
                    "description": (
                        "Verify invalid data is rejected correctly."
                    ),
                },
                {
                    "scenario_id": "SC-003",
                    "title": "Boundary values",
                    "scenario_type": "Boundary",
                    "priority": "Medium",
                    "description": (
                        "Verify configured minimum and maximum limits."
                    ),
                },
            ],
            "test_cases": [
                {
                    "test_case_id": "TC-001",
                    "title": "Verify successful submission",
                    "preconditions": ["User is authenticated"],
                    "steps": [
                        "Enter valid data",
                        "Submit",
                    ],
                    "expected_results": [
                        "Request is accepted",
                        "Expected confirmation is displayed",
                    ],
                    "priority": "High",
                },
                {
                    "test_case_id": "TC-002",
                    "title": "Verify invalid data rejection",
                    "preconditions": ["User is authenticated"],
                    "steps": [
                        "Enter invalid data",
                        "Submit",
                    ],
                    "expected_results": [
                        "Validation error is displayed",
                        "Request is not processed",
                    ],
                    "priority": "High",
                },
            ],
            "api_test_ideas": [
                "Verify HTTP status codes",
                "Validate required fields",
                "Verify invalid payload handling",
            ],
            "regression_areas": [
                "Primary workflow",
                "Validation",
                "Error handling",
            ],
        }


class OllamaProvider(LLMProvider):
    """
    Local Ollama provider.

    No API key is required.
    Ollama normally runs locally at:
        http://localhost:11434
    """

    def __init__(self, host: str = "http://localhost:11434"):
        try:
            from ollama import Client
        except ImportError as exc:
            raise RuntimeError(
                "The Ollama Python package is not installed. "
                "Run: pip install ollama"
            ) from exc

        self.host = host
        self.client = Client(host=host)

    def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        schema: dict,
        model: str,
    ) -> dict:

        try:
            response = self.client.chat(
                model=model,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt,
                    },
                    {
                        "role": "user",
                        "content": user_prompt,
                    },
                ],
                format=schema,
            )
        except Exception as exc:
            raise RuntimeError(
                f"Could not connect to Ollama at {self.host}. "
                f"Make sure Ollama is running and model '{model}' is installed. "
                f"Original error: {exc}"
            ) from exc

        try:
            content = response["message"]["content"]
            return json.loads(content)
        except (KeyError, TypeError, json.JSONDecodeError) as exc:
            raise RuntimeError(
                "Ollama returned an invalid JSON response."
            ) from exc


class OpenAIProvider(LLMProvider):
    """OpenAI cloud provider."""

    def __init__(self, api_key: str):
        from openai import OpenAI

        self.client = OpenAI(api_key=api_key)

    def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        schema: dict,
        model: str,
    ) -> dict:

        response = self.client.responses.create(
            model=model,
            input=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
            text={
                "format": {
                    "type": "json_schema",
                    "name": "qa_output",
                    "strict": True,
                    "schema": schema,
                }
            },
        )

        return json.loads(response.output_text)


class AzureOpenAIProvider(LLMProvider):
    """Azure OpenAI provider."""

    def __init__(
        self,
        endpoint: str,
        api_key: str,
        api_version: str,
    ):
        from openai import AzureOpenAI

        self.client = AzureOpenAI(
            azure_endpoint=endpoint,
            api_key=api_key,
            api_version=api_version,
        )

    def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        schema: dict,
        model: str,
    ) -> dict:

        response = self.client.responses.create(
            model=model,
            input=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
            text={
                "format": {
                    "type": "json_schema",
                    "name": "qa_output",
                    "strict": True,
                    "schema": schema,
                }
            },
        )

        return json.loads(response.output_text)


def create_provider(settings):
    """
    Create the configured LLM provider.

    Supported providers:
        demo
        ollama
        openai
        azure
    """

    provider = settings.llm_provider.lower().strip()

    if provider == "demo":
        return DemoProvider()

    if provider == "ollama":
        return OllamaProvider()

    if provider == "openai":
        if not settings.openai_api_key:
            raise ValueError(
                "OPENAI_API_KEY is not configured."
            )

        return OpenAIProvider(
            settings.openai_api_key
        )

    if provider == "azure":
        if (
            not settings.azure_openai_endpoint
            or not settings.azure_openai_api_key
        ):
            raise ValueError(
                "Azure OpenAI endpoint/key is not configured."
            )

        return AzureOpenAIProvider(
            settings.azure_openai_endpoint,
            settings.azure_openai_api_key,
            settings.azure_openai_api_version,
        )

    raise ValueError(
        f"Unsupported LLM provider: {settings.llm_provider}. "
        "Supported providers: demo, ollama, openai, azure."
    )