QA_SCHEMA = {
  "type": "object",
  "properties": {
    "requirement_analysis": {
      "type": "object",
      "properties": {
        "summary": {"type": "string"},
        "assumptions": {"type": "array", "items": {"type": "string"}},
        "gaps": {"type": "array", "items": {"type": "string"}},
        "acceptance_criteria": {"type": "array", "items": {"type": "string"}},
        "risks": {"type": "array", "items": {"type": "string"}}
      },
      "required": ["summary","assumptions","gaps","acceptance_criteria","risks"],
      "additionalProperties": False
    },
    "scenarios": {"type": "array", "items": {
      "type": "object",
      "properties": {
        "scenario_id": {"type": "string"}, "title": {"type": "string"},
        "scenario_type": {"type": "string"}, "priority": {"type": "string"},
        "description": {"type": "string"}
      },
      "required": ["scenario_id","title","scenario_type","priority","description"],
      "additionalProperties": False
    }},
    "test_cases": {"type": "array", "items": {
      "type": "object",
      "properties": {
        "test_case_id": {"type": "string"}, "title": {"type": "string"},
        "preconditions": {"type": "array","items":{"type":"string"}},
        "steps": {"type": "array","items":{"type":"string"}},
        "expected_results": {"type": "array","items":{"type":"string"}},
        "priority": {"type": "string"}
      },
      "required": ["test_case_id","title","preconditions","steps","expected_results","priority"],
      "additionalProperties": False
    }},
    "api_test_ideas": {"type":"array","items":{"type":"string"}},
    "regression_areas": {"type":"array","items":{"type":"string"}}
  },
  "required": ["requirement_analysis","scenarios","test_cases","api_test_ideas","regression_areas"],
  "additionalProperties": False
}

BUG_SCHEMA = {
  "type":"object",
  "properties":{
    "summary":{"type":"string"},
    "probable_root_cause":{"type":"string"},
    "severity":{"type":"string"},
    "priority":{"type":"string"},
    "affected_areas":{"type":"array","items":{"type":"string"}},
    "investigation_steps":{"type":"array","items":{"type":"string"}},
    "regression_tests":{"type":"array","items":{"type":"string"}}
  },
  "required":["summary","probable_root_cause","severity","priority","affected_areas","investigation_steps","regression_tests"],
  "additionalProperties":False
}
