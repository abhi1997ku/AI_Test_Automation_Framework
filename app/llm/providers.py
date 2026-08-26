import json
from copy import deepcopy

from app.llm.base import LLMProvider


# ============================================================
# Gemini Schema Helper
# ============================================================

def _prepare_gemini_schema(schema):
    """
    Prepare the shared Pydantic JSON schema for Gemini.

    Gemini does not accept every JSON Schema keyword generated
    by Pydantic, so unsupported keywords are removed from a copy.
    """

    if isinstance(schema, dict):
        cleaned = {}

        for key, value in schema.items():

            if key == "additionalProperties":
                continue

            cleaned[key] = _prepare_gemini_schema(value)

        return cleaned

    if isinstance(schema, list):
        return [
            _prepare_gemini_schema(item)
            for item in schema
        ]

    return schema


# ============================================================
# Demo Provider
# ============================================================

class DemoProvider(LLMProvider):
    """
    Offline provider for local UI/testing without an API key.
    """

    def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        schema: dict,
        model: str,
    ) -> dict:

        if "defect report" in user_prompt.lower():
            return {
                "summary": (
                    "Demo defect analysis for local UI testing."
                ),
                "probable_root_cause": (
                    "Potential validation or service-layer handling "
                    "issue; verify logs and recent changes."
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
                    "Business rules are not fully specified "
                    "in the demo requirement."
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
                    "preconditions": [
                        "User is authenticated"
                    ],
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
                    "preconditions": [
                        "User is authenticated"
                    ],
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


# ============================================================
# Ollama Provider
# ============================================================

class OllamaProvider(LLMProvider):
    """
    Local Ollama provider.
    """

    def __init__(
        self,
        host: str = "http://localhost:11434",
    ):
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
                f"Make sure Ollama is running and model '{model}' "
                f"is installed. Original error: {exc}"
            ) from exc

        try:
            content = response["message"]["content"]

            return json.loads(content)

        except (
            KeyError,
            TypeError,
            json.JSONDecodeError,
        ) as exc:
            raise RuntimeError(
                "Ollama returned an invalid JSON response."
            ) from exc


# ============================================================
# Gemini Provider
# ============================================================

class GeminiProvider(LLMProvider):
    """
    Google Gemini provider using google-genai.
    """

    def __init__(self, api_key: str):
        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY is not configured."
            )

        try:
            from google import genai

        except ImportError as exc:
            raise RuntimeError(
                "The google-genai package is not installed. "
                "Run: pip install google-genai"
            ) from exc

        self.client = genai.Client(
            api_key=api_key
        )

    def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        schema: dict,
        model: str,
    ) -> dict:

        gemini_schema = _prepare_gemini_schema(
            deepcopy(schema)
        )

        prompt = (
            f"{system_prompt}\n\n"
            f"{user_prompt}\n\n"
            "Return ONLY valid JSON matching the supplied schema. "
            "Do not return markdown or explanations."
        )

        try:
            response = self.client.models.generate_content(
                model=model,
                contents=prompt,
                config={
                    "response_mime_type": "application/json",
                    "response_schema": gemini_schema,
                },
            )

        except Exception as exc:
            error_text = str(exc)
            if "401" in error_text or "UNAUTHENTICATED" in error_text:
                raise RuntimeError(
                    "Gemini authentication failed. Set GEMINI_API_KEY in .env "
                    "to a Google AI Studio API key, not an OAuth access token, "
                    "service-account JSON value, or 'Bearer ...' token. "
                    "Restart Streamlit after changing .env."
                ) from exc

            raise RuntimeError(
                f"Gemini request failed for model '{model}'. "
                f"Original error: {exc}"
            ) from exc

        if response is None:
            raise RuntimeError(
                "Gemini returned an empty response."
            )

        try:
            content = response.text

        except Exception as exc:
            raise RuntimeError(
                "Unable to read Gemini response."
            ) from exc

        if not content:
            raise RuntimeError(
                "Gemini returned an empty response."
            )

        try:
            return json.loads(content)

        except json.JSONDecodeError as exc:
            raise RuntimeError(
                "Gemini returned invalid JSON content."
            ) from exc


# ============================================================
# OpenAI Provider
# ============================================================

class OpenAIProvider(LLMProvider):
    """
    OpenAI cloud provider.
    """

    def __init__(self, api_key: str):
        if not api_key:
            raise ValueError(
                "OPENAI_API_KEY is not configured."
            )

        try:
            from openai import OpenAI

        except ImportError as exc:
            raise RuntimeError(
                "The openai package is not installed. "
                "Run: pip install openai"
            ) from exc

        self.client = OpenAI(
            api_key=api_key
        )

    def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        schema: dict,
        model: str,
    ) -> dict:

        try:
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

        except Exception as exc:
            raise RuntimeError(
                f"OpenAI request failed for model '{model}'. "
                f"Original error: {exc}"
            ) from exc

        try:
            return json.loads(
                response.output_text
            )

        except (
            AttributeError,
            TypeError,
            json.JSONDecodeError,
        ) as exc:
            raise RuntimeError(
                "OpenAI returned invalid JSON content."
            ) from exc


# ============================================================
# Azure OpenAI Provider
# ============================================================

class AzureOpenAIProvider(LLMProvider):
    """
    Azure OpenAI provider.
    """

    def __init__(
        self,
        endpoint: str,
        api_key: str,
        api_version: str,
    ):
        if not endpoint:
            raise ValueError(
                "AZURE_OPENAI_ENDPOINT is not configured."
            )

        if not api_key:
            raise ValueError(
                "AZURE_OPENAI_API_KEY is not configured."
            )

        try:
            from openai import AzureOpenAI

        except ImportError as exc:
            raise RuntimeError(
                "The openai package is not installed. "
                "Run: pip install openai"
            ) from exc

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

        try:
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

        except Exception as exc:
            raise RuntimeError(
                f"Azure OpenAI request failed for model '{model}'. "
                f"Original error: {exc}"
            ) from exc

        try:
            return json.loads(
                response.output_text
            )

        except (
            AttributeError,
            TypeError,
            json.JSONDecodeError,
        ) as exc:
            raise RuntimeError(
                "Azure OpenAI returned invalid JSON content."
            ) from exc


# ============================================================
# Provider Factory
# ============================================================

def create_provider(
    settings,
    provider_name: str | None = None,
):
    """
    Create an LLM provider.

    provider_name can be supplied by the UI.
    If omitted, settings.llm_provider is used.

    Supported:
        demo
        ollama
        gemini
        openai
        azure
    """

    provider = (
        provider_name
        or settings.llm_provider
    ).lower().strip()

    # --------------------------------------------------------
    # Demo
    # --------------------------------------------------------

    if provider == "demo":
        return DemoProvider()

    # --------------------------------------------------------
    # Ollama
    # --------------------------------------------------------

    if provider == "ollama":
        return OllamaProvider()

    # --------------------------------------------------------
    # Gemini
    # --------------------------------------------------------

    if provider == "gemini":

        if not settings.gemini_api_key:
            raise ValueError(
                "GEMINI_API_KEY is not configured."
            )

        return GeminiProvider(
            settings.gemini_api_key
        )

    # --------------------------------------------------------
    # OpenAI
    # --------------------------------------------------------

    if provider == "openai":

        if not settings.openai_api_key:
            raise ValueError(
                "OPENAI_API_KEY is not configured."
            )

        return OpenAIProvider(
            settings.openai_api_key
        )

    # --------------------------------------------------------
    # Azure
    # --------------------------------------------------------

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
        f"Unsupported LLM provider: {provider}. "
        "Supported providers: "
        "demo, ollama, gemini, openai, azure."
    )