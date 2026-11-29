from dataclasses import dataclass
from math import isfinite

@dataclass(frozen=True)
class Survey:
    uid: str
    edition: int
    start: str
    end: str
    meters: int
    width: int
    grade: float
    surface: str
    recorded: str
    bidirectional: bool
    sheltered: bool
    closed: bool

    @classmethod
    def read(cls, record, timestamp):
        numeric = (record['meters'], record['width'], record['grade'])
        if any(type(n) not in (int,float) or not isfinite(n) for n in numeric):
            raise ValueError('测绘数值不合法')
        if not 1 <= numeric[0] <= 5000 or not 1 <= numeric[1] <= 800 or abs(numeric[2]) > 40:
            raise ValueError('测绘数值越界')
        if record['from'] == record['to']:
            raise ValueError('测绘起止重复')
        return cls(
            record['id'], record['rev'], record['from'], record['to'],
            int(numeric[0]), int(numeric[1]), float(numeric[2]), record['surface'], timestamp,
            record.get('two_way', True), record.get('sheltered', False), record.get('closed', False),
        )
