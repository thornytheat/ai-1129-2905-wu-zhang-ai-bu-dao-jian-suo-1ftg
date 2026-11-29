from .assess import quality, build_cards, outcome, route_proof

def run(case, previous):
    screen = previous['barrier_screen']
    pool = {path['id']:path for path in screen['passed']}
    ranked = previous['gradient_rank']['ranking']
    surveys = previous['trail_versions']['surveys']
    total = len(previous['path_connectivity']['paths'])
    cards = build_cards(pool, ranked, surveys, 7)
    score = quality(case['query'].get('judgments',{}), [card.identifier for card in cards], 7)
    summary = outcome(cards, screen['denied'], total)
    if cards and screen['denied']:
        summary += f"，另有 {len(screen['denied'])} 条受阻"
    return {
        'summary': summary,
        'metrics': {'推荐路线':len(cards), '超出展示':len(ranked)-len(cards), 'NDCG@7':round(score['ndcg'],5) if score['ndcg'] is not None else score['state']},
        'rows': [{'id':card.identifier,'title':card.name,'detail':card.display(),'value':card.meters} for card in cards],
        'evaluation': score,
        'evidence': route_proof(cards, pool, surveys),
    }
