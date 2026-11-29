from .fusion import cost, rank, baseline_gap
from .timing import margin, order_by_buffer, tradeoff
from ..itinerary.contracts import local_time


def run(case, previous):
    selected = previous['barrier_screen']['passed']
    request = previous['access_profile']['request']
    surveys = {section['uid']:section for section in previous['trail_versions']['surveys']}
    costs = [cost(path, surveys, request) for path in selected]
    ranked = rank(costs)
    schedules = {path['id']: path['schedule'] for path in selected}
    ordered = order_by_buffer(ranked, schedules, request)
    margins = {item.cost.route: margin(schedules.get(item.cost.route), request) for item in ordered}
    evidence = []
    for place, item in enumerate(ordered, 1):
        card = item.evidence()
        card['place'] = place
        card['timing'] = margins[item.cost.route]
        evidence.append(card)
    comparison = baseline_gap(costs, ranked)
    if request.get('latest_arrival') is not None and comparison is not None:
        comparison = {**comparison, 'timing_tradeoff': tradeoff(ranked, ordered, schedules, request)}
    deadline = request.get('latest_arrival')
    metrics = {
        '参与排名': len(evidence),
        '首位评分': round(evidence[0]['score'], 5) if evidence else '无',
        '最晚到达': local_time(deadline, request['offset_minutes']) if deadline else '不限',
        '最小到达余量秒': min((row['timing']['arrival_headroom_seconds']
                                 for row in evidence
                                 if row['timing']['arrival_headroom_seconds'] is not None),
                                default='无'),
    }
    return {
        'summary': '距离、体力和净宽余量分别按名次计分；有最晚到达时先看可再等的余量',
        'metrics': metrics,
        'rows': [{'id': row['id'], 'title': row['id'],
                  'detail': _detail(row), 'value': round(row['score'], 5)} for row in evidence],
        'ranking': evidence,
        'comparison': comparison,
    }


def _detail(row):
    channels = ' / '.join(map(str, row['rank_channels']))
    timing = row['timing']
    extra = []
    if timing['arrival_headroom_seconds'] is not None:
        extra.append(f"余 {_span(timing['arrival_headroom_seconds'])}")
    if timing['wait_remaining_seconds'] is not None:
        extra.append(f"可再等 {_span(timing['wait_remaining_seconds'])}")
    suffix = f" · {' · '.join(extra)}" if extra else ''
    return f'距离 / 体力 / 宽度名次 {channels}{suffix}'


def _span(seconds):
    seconds = int(seconds)
    sign = '-' if seconds < 0 else ''
    minutes, rest = divmod(abs(seconds), 60)
    return f'{sign}{minutes} 分 {rest:02d} 秒'
