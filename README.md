# AI Quality Engineering Platform

An AI-assisted QA workspace for turning requirements and defect reports into structured, reviewable quality artifacts.

## Features

- Analyze requirements and identify missing information.
- Generate test scenarios, test cases, API test ideas, and regression areas.
- Upload requirements as PDF, TXT, Markdown, XLSX, or XLSM files.
- Export generated QA packs as TXT, XLSX, PDF, or JSON.
- Analyze defects and produce probable root cause, investigation steps, and regression tests.
- Validate model output against Pydantic schemas and deterministic QA rules.
- Use Demo, Ollama, Gemini, OpenAI, or Azure OpenAI provider adapters.

## Quick Start

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Run the tests:

```powershell
python -m pytest -q
```

Start the Streamlit application:

```powershell
streamlit run ui/streamlit_app.py
```

For a no-key local demonstration, set `LLM_PROVIDER=demo` in `.env`. See [docs/LOCAL_SETUP.md](docs/LOCAL_SETUP.md) for provider configuration.

## Application Workflow

```text
Pasted or uploaded requirement
              |
              v
      Streamlit input layer
              |
              v
          QAService
              |
              v
       LLM provider adapter
              |
              v
       Structured JSON response
              |
       +------+------+
       |             |
 Pydantic schema  QA rule validator
       |             |
       +------+------+
              v
       Reviewable QA pack
              |
              v
       TXT/XLSX/PDF/JSON
```

## Project Layout

| Path | Responsibility |
| --- | --- |
| `app/config.py` | Environment-backed application settings |
| `app/factory.py` | Creates configured QA services |
| `app/services.py` | Requirement and defect analysis use cases |
| `app/file_io.py` | Requirement parsing and result export |
| `app/models.py` | Pydantic application models |
| `app/validators.py` | Structural and deterministic output validation |
| `app/llm/` | Provider contract, adapters, and JSON schemas |
| `ui/streamlit_app.py` | Streamlit user interface |
| `tests/` | Unit tests |
| `docs/` | Setup, architecture, security, evaluation, and usage guides |

## Provider Configuration

Copy `.env.example` to `.env` when that file is available, then choose one provider:

```text
LLM_PROVIDER=demo
```

Cloud providers require their corresponding API key. Never commit `.env` or place confidential customer data in prompts without organizational approval. The Demo provider makes no external calls.

## Documentation

- [Local setup](docs/LOCAL_SETUP.md)
- [User guide](docs/USER_GUIDE.md)
- [File input and output workflow](docs/FILE_WORKFLOW.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Evaluation strategy](docs/EVALUATION.md)
- [Security guidance](docs/SECURITY.md)