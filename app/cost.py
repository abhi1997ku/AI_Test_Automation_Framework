# Approximate configurable pricing table.
# Update these values when the approved provider publishes current pricing.
MODEL_PRICING_USD_PER_1M = {
    "gpt-5-nano": {"input": 0.05, "output": 0.40},
    "gpt-5-mini": {"input": 0.25, "output": 2.00},
}

def estimate_cost(model: str, input_tokens: int | None, output_tokens: int | None) -> float | None:
    if input_tokens is None or output_tokens is None:
        return None
    price = MODEL_PRICING_USD_PER_1M.get(model)
    if not price:
        return None
    return (input_tokens / 1_000_000 * price["input"]) + (
        output_tokens / 1_000_000 * price["output"]
    )
