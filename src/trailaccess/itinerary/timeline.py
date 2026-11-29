"""把封闭公告与逐段通行时刻放到同一时间轴上。

封闭公告只在发布后生效：发布时刻晚于本次回放时点的公告不进入回放。
半开区间 ``[begins, ends)``：一段路段的通行时段只要与该区间有重叠即不可通行，
必须等公告结束、待某段通行时段完全落在开放区间内才能走。
"""
from datetime import datetime, timedelta, timezone
from math import ceil

from .contracts import Blockage, LegTime, Schedule, local_time, seconds_between


def _moment(value):
    if isinstance(value, datetime):
        if value.utcoffset() is None:
            raise ValueError('时刻缺少时区')
        return value.astimezone(timezone.utc)
    parsed = datetime.fromisoformat(value)
    if parsed.utcoffset() is None:
        raise ValueError('时刻缺少时区')
    return parsed.astimezone(timezone.utc)


def visible_windows(records, replay_at):
    """返回 (路段 -> 生效半开窗口列表, 跳过统计)。

    只保留 ``issued <= replay_at`` 的公告；发布晚于回放时点的记录对本次回放不可见。
    """
    from ..barrier_screen.contracts import Closure

    windows = {}
    skipped = 0
    for record in records:
        try:
            closure = Closure.from_record(record)
        except (KeyError, TypeError, ValueError):
            skipped += 1
            continue
        if closure.issued > replay_at:
            skipped += 1
            continue
        windows.setdefault(closure.survey, []).append(closure)
    ordered = {
        edge: sorted(items, key=lambda item: (item.begins, item.ends, item.reason))
        for edge, items in windows.items()
    }
    return ordered, skipped


def sheltered_nodes(surveys):
    """可停留等候的遮蔽节点：至少一条遮蔽路段的端点。"""
    covered = set()
    for section in surveys:
        if section.get('sheltered'):
            covered.add(section['start'])
            covered.add(section['end'])
    return covered


def _leg_seconds(meters, pace_m_per_min):
    if pace_m_per_min <= 0:
        raise ValueError('步速必须为正')
    return int(ceil(meters / pace_m_per_min * 60))


def _overlaps(enter, leave, windows):
    """[enter, leave] 与任一封闭窗口 [begins, ends) 有重叠则返回该窗口。"""
    for window in windows:
        if enter < _moment(window.ends) and _moment(window.begins) < leave:
            return window
    return None


def _wait_until(windows, enter, travel_seconds):
    """找出能让通行时段完全避开封闭的最早进入时刻；返回 (时刻, 触发窗口)。"""
    leave = _moment(enter) + timedelta(seconds=travel_seconds)
    conflict = _overlaps(_moment(enter), leave, windows)
    first = conflict
    while conflict is not None:
        enter = _moment(conflict.ends)
        leave = enter + timedelta(seconds=travel_seconds)
        conflict = _overlaps(enter, leave, windows)
    return enter, first


def plan(path, surveys, closures, request):
    """按约定出发时刻为一条路径排出逐段时刻。

    在岔口需要等候开放时，若该节点无遮蔽则不能停留；全程等候不得超过约定上限。
    """
    pace = request['pace_m_per_min']
    wait_cap = request['max_wait_seconds']
    needs_shelter = request['wait_needs_shelter']
    deadline = request.get('latest_arrival')
    offset = request.get('offset_minutes', 0)
    cover = sheltered_nodes(surveys)
    board = {section['uid']: section for section in surveys}

    def clock_label(value):
        return local_time(value, offset)[11:19]

    clock = _moment(request['depart'])
    total_wait = 0
    legs = []
    for link in path['links']:
        uid = link['id']
        section = board[uid]
        windows = closures.get(uid, [])
        here = path['nodes'][len(legs)]
        travel = _leg_seconds(section['meters'], pace)

        ready, conflict = _wait_until(windows, clock, travel)
        wait_here = int((ready - clock).total_seconds())
        reason = f'（{conflict.reason}）' if conflict is not None else ''
        if wait_here > 0:
            if needs_shelter and here not in cover:
                return Blockage(
                    'UNSHELTERED_WAIT', uid, here, clock.isoformat(),
                    f'{clock_label(clock)} 需在 {here} 等 {uid} 开放{reason}，但该岔口无遮蔽，不能停留',
                )
            if total_wait + wait_here > wait_cap:
                return Blockage(
                    'WAIT_LIMIT', uid, here, clock.isoformat(),
                    f'{clock_label(clock)} 起在 {here} 等 {uid} 开放{reason}需 {_duration(wait_here)}，'
                    f'连同已等 {_duration(total_wait)} 超出 {_duration(wait_cap)} 上限',
                )
            total_wait += wait_here
            clock = ready

        enter = clock
        leave = enter + timedelta(seconds=travel)
        legs.append(LegTime(uid, section['start'], section['end'],
                            enter.isoformat(), leave.isoformat(), wait_here, section['meters']))
        clock = leave

    arrive = clock
    if deadline is not None:
        overrun = seconds_between(deadline, arrive)  # 正数代表迟到
        if overrun > 0:
            return Blockage(
                'LATE_ARRIVAL', None, path['nodes'][-1], arrive.isoformat(),
                f'{clock_label(request["depart"])} 出发，{clock_label(arrive)} 才到 {path["nodes"][-1]}，'
                f'晚于最晚到达 {clock_label(deadline)} 共 {_duration(overrun)}',
            )
    return Schedule(
        depart=request['depart'],
        arrive=arrive.isoformat(),
        pace_m_per_min=pace,
        deadline=deadline,
        total_wait_seconds=total_wait,
        wait_budget_seconds=wait_cap,
        legs=tuple(legs),
    )


def _duration(seconds):
    seconds = int(seconds)
    sign = '-' if seconds < 0 else ''
    seconds = abs(seconds)
    minutes, rest = divmod(seconds, 60)
    return f'{sign}{minutes} 分 {rest:02d} 秒'
