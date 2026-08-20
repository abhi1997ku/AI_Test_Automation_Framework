from app.validators import requirement_completeness

def test_requirement_completeness_is_bounded():
    score, missing = requirement_completeness(
        "Customer should submit a loan application and receive a result when valid."
    )
    assert 0 <= score <= 100
    assert isinstance(missing, list)
