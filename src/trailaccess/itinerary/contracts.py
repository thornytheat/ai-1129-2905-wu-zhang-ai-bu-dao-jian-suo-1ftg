from dataclasses import dataclass, asdict
from datetime import datetime, timedelta, timezone


def _moment(value):
    if isinstance(value, datetime):
        if value.utcoffset() is None:
            raise ValueError('时刻缺少时区')
        return value.astimezone(timezone.utc)
    parsed = datetime.fromisoformat(value)
    if parsed.utcoffset() is None:
        raise ValueError('时刻缺少时区')
    return parsed.astimezone(timezone.utc)


def seconds_between(start, end):
    """end - start，精确到秒。"""
    return int((_moment(end) - _moment(start)).total_seconds())


def local_time(value, offset_minutes):
    """把 UTC 时刻换算回约定时区的本地时刻，附上该时区偏移。"""
    zone = timezone(timedelta(minutes=offset_minutes))
    return _moment(value).astimezone(zone).isoformat()


@dataclass(frozen=True)
class LegTime:
    """一段路段的进入与离开时刻（UTC ISO）。"""

    section: str
    start: str
    stop: str
    enter: str
    leave: str
    wait_seconds: int
    meters: int

    def record(self):
        return asdict(self)


@dataclass(frozen=True)
class Schedule:
    """整条行程的逐段时刻与等候账目。"""

    depart: str
    arrive: str
    pace_m_per_min: float
    deadline: str | None
    total_wait_seconds: int
    wait_budget_seconds: int
    legs: tuple[LegTime, ...]

    @property
    def arrival_headroom_seconds(self):
        if self.deadline is None:
            return None
        # deadline - arrive：正数表示按约定出发仍能提前到达的秒数。
        return seconds_between(self.arrive, self.deadline)

    @property
    def wait_remaining_seconds(self):
        return self.wait_budget_seconds - self.total_wait_seconds

    def record(self, offset_minutes=None):
        legs = []
        for leg in self.legs:
            item = leg.record()
            item['arrive_here'] = item['leave']
            if offset_minutes is not None:
                item['enter_label'] = local_time(leg.enter, offset_minutes)
                item['leave_label'] = local_time(leg.leave, offset_minutes)
            legs.append(item)
        return {
            'depart': self.depart,
            'arrive': self.arrive,
            'pace_m_per_min': self.pace_m_per_min,
            'deadline': self.deadline,
            'total_wait_seconds': self.total_wait_seconds,
            'wait_budget_seconds': self.wait_budget_seconds,
            'wait_remaining_seconds': self.wait_remaining_seconds,
            'arrival_headroom_seconds': self.arrival_headroom_seconds,
            'legs': legs,
        }


@dataclass(frozen=True)
class Blockage:
    """说明行程卡在哪一段、哪个节点、哪个时刻。"""

    code: str
    section: str | None
    node: str
    at: str
    detail: str

    def display(self):
        return self.detail
