from app.validators import QAOutputValidator, requirement_completeness
from app.services import QAService


SHOPPING_CART_REQUIREMENT = """
As an online shopper,
I want to click an 'Add to Cart' button on a product page,
so that I can save the item and purchase it later.

Given I am on a valid product detail page,
When I select my desired quantity and click the 'Add to Cart' button,
Then the item is successfully added to my active shopping session cart,
and the cart icon item-counter in the global header updates instantly
without a full page refresh,
and a success toast notification banner appears confirming the exact item added.
"""


def test_requirement_completeness_is_bounded():
    score, missing = requirement_completeness(
        "Customer should submit a loan application and receive a result when valid."
    )
    assert 0 <= score <= 100
    assert isinstance(missing, list)


def test_requirement_completeness_recognizes_qualified_story_actor():
    score, missing = requirement_completeness(
        SHOPPING_CART_REQUIREMENT
    )

    assert score >= 60
    assert "actor" not in missing


def test_validator_flags_omitted_explicit_cart_behaviors():
    issues = QAOutputValidator()._check_requirement_coverage(
        SHOPPING_CART_REQUIREMENT,
        {
            "requirement_analysis": {"summary": "add to cart"},
            "scenarios": [],
            "test_cases": [],
            "api_test_ideas": [],
            "regression_areas": [],
        },
    )

    missing = {issue.value for issue in issues}
    assert "cart icon" in missing
    assert "toast" in missing
    assert "exact item added" in missing
    assert "scenarios" in missing
    assert any(
        issue.category == "INCOMPLETE_SCENARIO_COVERAGE"
        for issue in issues
    )
    assert any(
        issue.category == "INCOMPLETE_NEGATIVE_COVERAGE"
        for issue in issues
    )


def test_validator_accepts_specific_negative_scenarios():
    issues = QAOutputValidator()._check_requirement_coverage(
        SHOPPING_CART_REQUIREMENT,
        {
            "scenarios": [
                {"scenario_type": "Negative - Backend Failure"},
                {"scenario_type": "Negative - Below Minimum Quantity"},
                {"scenario_type": "Negative - Above Maximum Quantity"},
            ],
        },
    )

    assert not any(
        issue.category == "INCOMPLETE_NEGATIVE_COVERAGE"
        for issue in issues
    )


def test_service_completes_missing_quantity_boundary_scenarios():
    payload = {
        "scenarios": [],
        "test_cases": [],
    }

    completed = QAService._complete_cart_negative_coverage(
        SHOPPING_CART_REQUIREMENT,
        payload,
    )

    scenario_types = {
        scenario["scenario_type"]
        for scenario in completed["scenarios"]
    }
    assert "Negative - Below Minimum Quantity" in scenario_types
    assert "Negative - Above Maximum Quantity" in scenario_types
    assert len(completed["test_cases"]) == 2
