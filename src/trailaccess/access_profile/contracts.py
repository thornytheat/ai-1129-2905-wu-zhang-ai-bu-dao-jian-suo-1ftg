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

def code(value, name):
    if isinstance(value, str) and value.strip():
        return value.strip().upper()
    raise TravelInput(f'{name}不能为空')
