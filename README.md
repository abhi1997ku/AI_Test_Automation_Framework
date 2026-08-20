# AI Quality Engineering Platform

An AI-powered Quality Engineering platform for requirement analysis, test design, AI output validation, defect analysis, and test automation.

## Overview

The platform uses Large Language Models (LLMs) to assist QA engineers in transforming software requirements into structured and testable QA artifacts.

It is designed with a focus on:

- Requirement analysis
- Test scenario generation
- Test case generation
- AI output validation
- Defect analysis and root-cause analysis
- API testing ideas
- Regression test identification
- Test automation
- Configurable LLM providers
- Local LLM execution using Ollama

## Current Architecture

```text
Requirement / Defect
        │
        ▼
   QA Service Layer
        │
        ▼
    LLM Provider
        │
   ┌────┴─────┐
   │          │
Ollama     OpenAI
   │          │
   └────┬─────┘
        ▼
 Structured JSON
        │
        ▼
 Pydantic Schema Validation
        │
        ▼
 AI Output Validation
        │
        ▼
 QA Artifacts