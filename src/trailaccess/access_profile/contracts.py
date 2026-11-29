from dataclasses import dataclass
from datetime import datetime, timezone

@dataclass(frozen=True)
class AccessRequest:
    origin: str
    goal: str
    device: str
    min_width: int
    max_grade: float
    budget: int
    when: str
    surface: tuple[str, ...]
    must_have_shelter: bool
    depart: str
    latest_arrival: str | None
    max_wait_seconds: int
    pace_m_per_min: float
    wait_needs_shelter: bool
    offset_minutes: int

class TravelInput(ValueError):
    pass

def instant(value: str) -> str:
    try:
        result = datetime.fromisoformat(value)
        if result.utcoffset() is None:
            raise ValueError('偏移缺失')
        return result.astimezone(timezone.utc).isoformat()
    except (TypeError, ValueError) as error:
        raise TravelInput('查路时间必须包含时区') from error

def offset_minutes(value: str) -> int:
    """约定时刻的本地时区偏移，用于回放展示；不接受缺少偏移的输入。"""
    try:
        result = datetime.fromisoformat(value)
        if result.utcoffset() is None:
            raise ValueError('偏移缺失')
        return int(result.utcoffset().total_seconds() // 60)
    except (TypeError, ValueError) as error:
        raise TravelInput('查路时间必须包含时区') from error

def code(value, name):
    if isinstance(value, str) and value.strip():
        return value.strip().upper()
    raise TravelInput(f'{name}不能为空')
