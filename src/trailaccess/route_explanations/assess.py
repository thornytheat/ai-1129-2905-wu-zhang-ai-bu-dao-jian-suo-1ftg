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

def outcome(found, filtered, candidates):
    if found:
        return '可建议通行'
    if filtered and candidates:
        return '查到路线，均触发通行限制'
    return '当前入口、终点和距离范围内无路线'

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
