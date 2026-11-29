from .assess import (quality, build_cards, outcome, route_proof, itinerary,
                     leg_line, choose_margin, _span)

def run(case, previous):
    screen = previous['barrier_screen']
    pool = {path['id']:path for path in screen['passed']}
    ranked = previous['gradient_rank']['ranking']
    surveys = previous['trail_versions']['surveys']
    request = previous['access_profile']['request']
    total = len(previous['path_connectivity']['paths'])
    cards = build_cards(pool, ranked, surveys, 7)
    score = quality(case['query'].get('judgments',{}), [card.identifier for card in cards], 7)
    summary = outcome(cards, screen['denied'], total, screen['denied'])
    if cards and screen['denied']:
        summary += f"，另有 {len(screen['denied'])} 条受阻"
    timings = itinerary({path['id']: path['schedule'] for path in screen['passed']},
                        request['offset_minutes'])
    tradeoff = previous['gradient_rank'].get('comparison', {}) or {}
    tradeoff = tradeoff.get('timing_tradeoff')
    note = choose_margin(tradeoff, timings) if tradeoff else None
    if note:
        summary += f"；{note}"
    metrics = {'推荐路线':len(cards), '超出展示':len(ranked)-len(cards),
               'NDCG@7':round(score['ndcg'],5) if score['ndcg'] is not None else score['state']}
    if cards and timings:
        labels = [row['arrival_headroom_label'] for row in timings.values() if row['arrival_headroom_label']]
        if labels:
            metrics['最紧到达余量'] = min(labels, key=_sort_key)
        waits = [row['total_wait_label'] for row in timings.values() if row['total_wait_label']]
        if any(row['total_wait_label'] != '0 分 00 秒' for row in timings.values()):
            metrics['最长等候'] = max(waits, key=_sort_key)
    rows = []
    for card in cards:
        timing = timings.get(card.identifier, {})
        leg_text = leg_line(timing.get('legs', []))
        window = _window(timing)
        rows.append({'id':card.identifier,'title':card.name,
                     'detail':card.display() + (f'；{window}' if window else '')
                               + (f'；{leg_text}' if leg_text else ''),
                     'value':card.meters})
    if tradeoff and not tradeoff['aligned']:
        rows.append({'id':'余量取舍', 'title':f"余量首选 {tradeoff['margin_first']}",
                     'detail':note, 'value':_span(tradeoff['buffer_gain_seconds'] or 0)})
    return {
        'summary': summary,
        'metrics': metrics,
        'rows': rows,
        'evaluation': score,
        'evidence': route_proof(cards, pool, surveys),
        'itineraries': {card.identifier: timings[card.identifier] for card in cards if card.identifier in timings},
    }


def _window(timing):
    """把出发、到达、等候与到达余量拼成一句行程概要。"""
    if not timing:
        return ''
    parts = [f"{timing['depart_label']} 出发", f"{timing['arrive_label']} 到达"]
    if timing['total_wait_label'] != '0 分 00 秒':
        parts.append(f"途中等 {timing['total_wait_label']}")
    if timing['arrival_headroom_label'] is not None:
        parts.append(f"到达余量 {timing['arrival_headroom_label']}")
    return ' · '.join(parts)


def _sort_key(label):
    if label is None:
        return 0
    sign = -1 if label.startswith('-') else 1
    minutes, rest = label.lstrip('-').split(' 分 ')
    return sign * (int(minutes) * 60 + float(rest.replace(' 秒', '')))
