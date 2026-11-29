from math import isfinite
from .contracts import AccessRequest, TravelInput, code, instant

DEVICES = {
    'manual': (95, 6.0, ('硬化', '防滑板')),
    'power': (105, 8.0, ('硬化', '防滑板', '压实')),
    'stroller': (80, 9.0, ('硬化', '防滑板', '压实')),
}

def bounded(value, lower, upper, label):
    if type(value) not in (int, float) or not isfinite(value):
        raise TravelInput(f'{label}须为有限数字')
    if not lower <= value <= upper:
        raise TravelInput(f'{label}应介于 {lower} 和 {upper}')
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
    shelter = raw.get('shelter', False)
    if type(shelter) is not bool:
        raise TravelInput('遮蔽条件须为布尔值')
    return AccessRequest(
        origin=start,
        goal=finish,
        device=device,
        min_width=int(bounded(raw.get('width', width), width, 300, '宽度')),
        max_grade=float(bounded(raw.get('grade', grade), 0, grade, '坡度')),
        budget=int(budget),
        when=instant(raw['when']),
        surface=surfaces,
        must_have_shelter=shelter,
    )

def search_window(request):
    return {
        'start': request.origin,
        'stop': request.goal,
        'limit_m': request.budget,
        'snapshot_utc': request.when,
    }
