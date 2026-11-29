"""到达余量与可等时长：时间维度上的取舍。"""
from math import isfinite


def margin(schedule, request):
    """把一张时刻表换算成可比较的余量。

    ``arrival_headroom_seconds`` 是距离最晚到达还剩多少，
    ``wait_remaining_seconds`` 是全程等候上限里还剩多少，
    ``buffer_seconds`` 取两者较小值：再等更久就会同时挤掉到达余量和等候限额。
    """
    if schedule is None:
        return {'arrival_headroom_seconds': None, 'wait_remaining_seconds': None,
                'wait_used_seconds': None, 'buffer_seconds': None}
    record = schedule if isinstance(schedule, dict) else schedule.record()
    headroom = record.get('arrival_headroom_seconds')
    wait_left = record.get('wait_remaining_seconds')
    used = record.get('total_wait_seconds', 0)
    if headroom is None:
        buffer = wait_left
    elif wait_left is None:
        buffer = headroom
    else:
        buffer = min(headroom, wait_left)
    return {
        'arrival_headroom_seconds': headroom,
        'wait_remaining_seconds': wait_left,
        'wait_used_seconds': used,
        'buffer_seconds': buffer,
    }


def order_by_buffer(ranked, schedules, request):
    """有最晚到达约束时，先按可再等的余量降序，再沿原有省力名次稳定排列。

    没有最晚到达约束时保持原有融合名次，避免余量在无约束时干扰路线偏好。
    """
    ranked = list(ranked)
    if request.get('latest_arrival') is None:
        return ranked
    buffers = {item.cost.route: margin(schedules.get(item.cost.route), request)['buffer_seconds']
               for item in ranked}
    return sorted(ranked, key=lambda item: -(buffers[item.cost.route] if buffers[item.cost.route] is not None else -1))


def tradeoff(ranked, ordered, schedules, request):
    """记录省力首选与余量首选之间的取舍，供坐席复核。"""
    if not ranked or not ordered:
        return None
    ease = ranked[0].cost
    pick = ordered[0].cost
    ease_margin = margin(schedules.get(ease.route), request)
    pick_margin = margin(schedules.get(pick.route), request)
    return {
        'aligned': ease.route == pick.route,
        'effort_first': ease.route,
        'margin_first': pick.route,
        'effort_delta': round(pick.effort - ease.effort, 3),
        'distance_delta': pick.distance - ease.distance,
        'buffer_gain_seconds': _delta(pick_margin['buffer_seconds'], ease_margin['buffer_seconds']),
    }


def _delta(a, b):
    if a is None or b is None:
        return None
    value = a - b
    return int(value) if isfinite(value) else None
