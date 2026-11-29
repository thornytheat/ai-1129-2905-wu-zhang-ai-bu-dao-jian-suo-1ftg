from math import isfinite
from .contracts import AccessRequest, TravelInput, code, instant, offset_minutes

DEVICES = {
    'manual': (95, 6.0, ('硬化', '防滑板')),
    'power': (105, 8.0, ('硬化', '防滑板', '压实')),
    'stroller': (80, 9.0, ('硬化', '防滑板', '压实')),
}

# 每器具有一个保守的默认步速（米/分钟）。
PACE = {'manual': 40.0, 'power': 55.0, 'stroller': 45.0}

def bounded(value, lower, upper, label):
    if type(value) not in (int, float) or not isfinite(value):
        raise TravelInput(f'{label}须为有限数字')
    if not lower <= value <= upper:
        raise TravelInput(f'{label}应介于 {lower} 和 {upper}')
    return value

def _boolean(value, label):
    if type(value) is not bool:
        raise TravelInput(f'{label}须为布尔值')
    return value

def interpret(raw):
    device = raw.get('device')
    if device not in DEVICES:
        raise TravelInput('不支持该通行器具')
    width, grade, surfaces = DEVICES[device]
    start = code(raw.get('origin'), '入口')
    finish = code(raw.get('goal'), '目的地')
    if start == finish:
        raise TravelInput('入口与终点须不同')
    budget = bounded(raw.get('budget', 1500), 50, 5000, '距离')
    shelter = _boolean(raw.get('shelter', False), '遮蔽条件')

    when = instant(raw['when'])
    depart = instant(raw.get('depart', raw['when']))
    deadline = raw.get('latest_arrival')
    deadline = instant(deadline) if deadline is not None else None
    if deadline is not None and deadline < depart:
        raise TravelInput('最晚到达时刻不能早于出发时刻')
    max_wait = int(bounded(raw.get('max_wait', 900), 0, 7200, '等候上限'))
    pace = float(bounded(raw.get('pace', PACE[device]), 1, 200, '步速'))
    wait_shelter = _boolean(raw.get('wait_needs_shelter', True), '等候遮蔽条件')

    return AccessRequest(
        origin=start,
        goal=finish,
        device=device,
        min_width=int(bounded(raw.get('width', width), width, 300, '宽度')),
        max_grade=float(bounded(raw.get('grade', grade), 0, grade, '坡度')),
        budget=int(budget),
        when=when,
        surface=surfaces,
        must_have_shelter=shelter,
        depart=depart,
        latest_arrival=deadline,
        max_wait_seconds=max_wait,
        pace_m_per_min=pace,
        wait_needs_shelter=wait_shelter,
        offset_minutes=offset_minutes(raw.get('depart', raw['when'])),
    )

def search_window(request):
    return {
        'start': request.origin,
        'stop': request.goal,
        'limit_m': request.budget,
        'snapshot_utc': request.when,
        'depart_utc': request.depart,
        'latest_arrival_utc': request.latest_arrival,
        'max_wait_seconds': request.max_wait_seconds,
        'pace_m_per_min': request.pace_m_per_min,
    }
