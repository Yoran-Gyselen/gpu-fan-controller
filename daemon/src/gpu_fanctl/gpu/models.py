from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class GPUState:
    temperature: int
    utilization: int
    power: float
    memory_used: int
    timestamp: datetime
