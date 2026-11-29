from collections import Counter
from .inspect import inspect, live_closures, affected_surveys

def run(case, previous):
    request = previous['access_profile']['request']
    candidate_paths = previous['path_connectivity']['paths']
    surveys = {section['uid']:section for section in previous['trail_versions']['surveys']}
    reports = live_closures(case['closures'], request['when'])
    accepted = []
    denied = {}
    totals = Counter()
    for path in candidate_paths:
        barriers = inspect(path, surveys, reports, request)
        if barriers:
            denied[path['id']] = [problem.display for problem in barriers]
            totals.update({problem.code for problem in barriers})
        else:
            accepted.append(path)
    rows = [{'id':path,'title':path,'detail':'；'.join(issues),'value':len(issues)}
            for path, issues in denied.items()]
    return {
        'summary': '硬约束要求每段均可通行，多个遮蔽点可互相替代',
        'metrics': {'可通行':len(accepted), '受阻':len(denied), '受封闭公告影响路段':len(affected_surveys(candidate_paths, reports))},
        'rows': rows,
        'passed': accepted,
        'denied': denied,
        'reasons': dict(totals),
    }
