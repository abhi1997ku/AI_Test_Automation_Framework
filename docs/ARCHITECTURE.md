# Architecture Guide

## Purpose

The AI QA Assistant is designed as a modular application rather than a single large prompt.

## Layers

### 1. UI layer

`ui/streamlit_app.py`

Responsible for:
- Collecting user input
- Showing results
- Triggering workflows
- Exporting JSON

It should not contain provider-specific API logic.

### 2. Service layer

`app/services.py`

Responsible for QA use cases:
- Requirement analysis
- Bug analysis
- Prompt construction
- Selecting the appropriate structured schema

This layer represents business behavior.

### 3. Provider abstraction

`app/llm/base.py`

Defines the contract every LLM provider must implement:

```python
generate_json(system_prompt, user_prompt, schema, model)
```

### 4. Provider adapters

`app/llm/providers.py`

Contains adapters for:
- OpenAI
- Azure OpenAI
- Anthropic

A new provider can be added without rewriting the QA service.

### 5. Schemas

`app/llm/schemas.py`

Defines the expected JSON structure sent to structured-output-capable providers.

### 6. Application models

`app/models.py`

Defines Pydantic models used by the application.

## Request lifecycle

```text
User input
   |
   v
Streamlit
   |
   v
QAService
   |
   v
Provider adapter
   |
   v
LLM API
   |
   v
JSON response
   |
   v
Application validation
   |
   v
Streamlit output
```

## Future production architecture

```text
                 Web UI
                    |
             API Gateway/Auth
                    |
             QA Orchestrator
                    |
       +------------+-------------+
       |            |             |
 Requirement     Test Design    Defect/RCA
 Agent            Agent          Agent
       |            |             |
       +------------+-------------+
                    |
             Model Router
          /         |                Cheap      Standard    Advanced
       Model       Model       Model
                    |
             Knowledge Layer
          /        |               Jira      Test DB     Docs
                    |
              Audit/Telemetry
```

## Extensibility

A new QA capability should generally follow:

1. Add a Pydantic result model.
2. Add an output schema.
3. Add a service method.
4. Add provider-neutral invocation.
5. Add UI integration.
6. Add unit tests.
7. Add documentation.

This keeps features isolated and maintainable.
