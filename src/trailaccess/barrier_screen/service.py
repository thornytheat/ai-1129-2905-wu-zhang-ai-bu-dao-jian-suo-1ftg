from collections import Counter

from .inspect import inspect, affected_surveys
from ..itinerary.timeline import visible_windows, plan
from ..itinerary.contracts import Blockage

TIMING_LABELS = {
    'UNSHELTERED_WAIT': '无遮蔽等候',
    'WAIT_LIMIT': '等候超限',
    'LATE_ARRIVAL': '超过最晚到达',
}


def run(case, previous):
    request = previous['access_profile']['request']
    candidate_paths = previous['path_connectivity']['paths']
    surveys = {section['uid']: section for section in previous['trail_versions']['surveys']}
    # 按约定出发时刻查路：发布晚于该时点的公告记录对本次回放不可见。
    windows, hidden = visible_windows(case['closures'], request['depart'])

    accepted = []
    denied = {}
    totals = Counter()
    for path in candidate_paths:
        barriers = inspect(path, surveys, {}, request)
        if barriers:
            denied[path['id']] = [problem.display for problem in barriers]
            totals.update({problem.code for problem in barriers})
            continue
        outcome = plan(path, previous['trail_versions']['surveys'], windows, request)
        if isinstance(outcome, Blockage):
            denied[path['id']] = [outcome.display()]
            totals[outcome.code] += 1
            continue
        accepted.append({**path, 'schedule': outcome.record()})

    rows = [{'id': path, 'title': path, 'detail': '；'.join(issues), 'value': len(issues)}
            for path, issues in denied.items()]
    metrics = {
        '可通行': len(accepted),
        '受阻': len(denied),
        '受封闭公告影响路段': len(affected_surveys(candidate_paths, windows)),
        '未发布公告不入回放': hidden,
    }
    for code, label in TIMING_LABELS.items():
        if totals.get(code):
            metrics[label] = totals[code]
    return {
        'summary': '按约定出发时刻逐段核对通行窗口、遮蔽等候与最晚到达',
        'metrics': metrics,
        'rows': rows,
        'passed': accepted,
        'denied': denied,
        'reasons': dict(totals),
    }
