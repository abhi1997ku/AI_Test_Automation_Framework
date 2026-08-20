import time
import uuid
from dataclasses import dataclass, asdict
from datetime import datetime, timezone

@dataclass
class UsageRecord:
    request_id: str
    operation: str
    provider: str
    model: str
    started_at: str
    latency_ms: int
    input_tokens: int | None = None
    output_tokens: int | None = None
    estimated_cost_usd: float | None = None
    status: str = "success"

class Timer:
    def __init__(self):
        self.started = time.perf_counter()
    def elapsed_ms(self) -> int:
        return int((time.perf_counter() - self.started) * 1000)

def new_request_id() -> str:
    return f"REQ-{datetime.now(timezone.utc):%Y%m%d}-{uuid.uuid4().hex[:8].upper()}"

def record_to_dict(record: UsageRecord) -> dict:
    return asdict(record)
