from .fusion import cost, rank, baseline_gap

def run(case, previous):
    selected = previous['barrier_screen']['passed']
    request = previous['access_profile']['request']
    surveys = {section['uid']:section for section in previous['trail_versions']['surveys']}
    costs = [cost(path, surveys, request) for path in selected]
    ranked = rank(costs)
    evidence = [item.evidence() for item in ranked]
    return {
        'summary': '距离、体力和净宽余量分别按名次计分',
        'metrics': {'参与排名':len(evidence),'首位评分':round(evidence[0]['score'],5) if evidence else '无'},
        'rows': [{'id':row['id'],'title':row['id'],
                  'detail':f"距离 / 体力 / 宽度名次 {' / '.join(map(str,row['rank_channels']))}",
                  'value':round(row['score'], 5)} for row in evidence],
        'ranking': evidence,
        'comparison': baseline_gap(costs, ranked),
    }
