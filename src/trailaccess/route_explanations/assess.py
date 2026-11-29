from math import fsum, log2
from .contracts import RouteCard, valid_labels

def dcg(values):
    return fsum((2 ** rating - 1) / log2(position + 2) for position,rating in enumerate(values))

def quality(gold, found, k):
    labels = valid_labels(gold)
    ideal = dcg(sorted(labels.values(),reverse=True)[:k])
    if ideal == 0:
        return {'state':'缺少正例', 'ndcg':None,'hit':None}
    displayed = list(dict.fromkeys(found))[:k]
    ratings = [labels.get(uid,0) for uid in displayed]
    return {'state':'已核对', 'ndcg':dcg(ratings)/ideal,'hit':any(rating>0 for rating in ratings)}

def build_cards(selection, ranking, surveys, k):
    by_uid = {leg['uid']:leg for leg in surveys}
    cards = []
    for place, result in enumerate(ranking[:k], 1):
        path = selection[result['id']]
        minimum = min(by_uid[leg['id']]['width'] for leg in path['links'])
        cards.append(RouteCard(result['id'], ' → '.join(path['nodes']), result['meters'],
                    result['peak'], round(result['effort'], 1), result['score'], place, minimum))
    return cards

def outcome(found, filtered, candidates, denied=None):
    if found:
        return '可建议通行'
    if filtered and candidates:
        detail = _first_blocker(denied if denied is not None else filtered)
        return '查到路线，均触发通行限制' + (f'；{detail}' if detail else '')
    return '当前入口、终点和距离范围内无路线'


def _first_blocker(denied):
    """从受阻清单里挑出最靠前的一条，坐席先看这条卡在哪。"""
    if not denied:
        return None
    identifier = next(iter(denied))
    issues = denied[identifier]
    return f'例如 {identifier}：{"；".join(issues)}'

def route_proof(cards, selection, surveys):
    by_id = {survey['uid']: survey for survey in surveys}
    output = {}
    for card in cards:
        observations = []
        actual_meters = 0
        for leg in selection[card.identifier]['links']:
            section = by_id[leg['id']]
            observations.append({
                'section': leg['id'],
                'survey_edition': section['edition'],
                'survey_recorded': section['recorded'],
                'width_cm': section['width'],
                'signed_grade_pct': leg['grade'],
                'length_m': leg['meters'],
            })
            actual_meters += leg['meters']
        if actual_meters != card.meters:
            raise ValueError(f'路线 {card.identifier} 的测绘里程不一致')
        output[card.identifier] = observations
    return output


def itinerary(schedules, offset_minutes):
    """把每条可通行路线的逐段时刻整理成可展示的行程，并标出等候与到达余量。"""
    output = {}
    for route, schedule in schedules.items():
        record = schedule if isinstance(schedule, dict) else schedule.record()
        legs = []
        for leg in record['legs']:
            item = dict(leg)
            item['enter_label'] = _label(item['enter'], offset_minutes)
            item['leave_label'] = _label(item['leave'], offset_minutes)
            item['wait_label'] = _span(item['wait_seconds']) if item.get('wait_seconds') else None
            legs.append(item)
        output[route] = {
            'depart_label': _label(record['depart'], offset_minutes),
            'arrive_label': _label(record['arrive'], offset_minutes),
            'total_wait_label': _span(record['total_wait_seconds']),
            'wait_remaining_label': _span(record['wait_remaining_seconds']),
            'arrival_headroom_label': (None if record['arrival_headroom_seconds'] is None
                                       else _span(record['arrival_headroom_seconds'])),
            'legs': legs,
        }
    return output


def leg_line(legs):
    """把逐段时刻压成一行：段 进→出（等候 x 分），便于工作台阅读。"""
    parts = []
    for leg in legs:
        text = f"{leg['section']} {leg['enter_label']}→{leg['leave_label']}"
        if leg.get('wait_label'):
            text += f"（等 {leg['wait_label']}）"
        parts.append(text)
    return ' · '.join(parts)


def choose_margin(tradeoff, itineraries):
    """说明为何把余量更大的路线排在前面，以及它牺牲了多少省力。"""
    if not tradeoff:
        return None
    if tradeoff['effort_first'] == tradeoff['margin_first']:
        return '省力首选与余量首选一致，无需取舍'
    gain = tradeoff.get('buffer_gain_seconds') or 0
    distance = tradeoff['distance_delta']
    detour = f'多走 {distance} 米' if distance >= 0 else f'少走 {-distance} 米'
    return (f"余量首选 {tradeoff['margin_first']} 比省力首选 {tradeoff['effort_first']} 多出可等 "
            f"{_span(gain)}，{detour}、体力差 {tradeoff['effort_delta']:g}")


def _label(value, offset_minutes):
    from ..itinerary.contracts import local_time
    return local_time(value, offset_minutes)[11:19]


def _span(seconds):
    seconds = int(seconds)
    sign = '-' if seconds < 0 else ''
    minutes, rest = divmod(abs(seconds), 60)
    return f'{sign}{minutes} 分 {rest:02d} 秒'
