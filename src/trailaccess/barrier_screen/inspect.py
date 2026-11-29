from collections import defaultdict
from .contracts import Closure, Barrier

def live_closures(records, time):
    board = defaultdict(set)
    for notice in records:
        closure = Closure.from_record(notice)
        if closure.applies(time):
            board[closure.survey].add(closure.reason)
    return {edge: sorted(reasons) for edge, reasons in board.items()}

def inspect(path, surveys, notices, request):
    problems = []
    covered = False
    for leg in path['links']:
        uid = leg['id']
        section = surveys[uid]
        covered |= section['sheltered']
        for reason in notices.get(uid, ()):
            problems.append(Barrier('LIVE_CLOSURE', uid, reason))
        if section['closed']:
            problems.append(Barrier('SURVEY_CLOSED', uid, '测绘标记为不可通行'))
        if section['width'] < request['min_width']:
            problems.append(Barrier('NARROW', uid, f"净宽 {section['width']} 厘米"))
        if abs(leg['grade']) > request['max_grade']:
            problems.append(Barrier('STEEP', uid, f"纵坡 {leg['grade']}%"))
        if section['surface'] not in request['surface']:
            problems.append(Barrier('SURFACE', uid, section['surface']))
    if request['must_have_shelter'] and not covered:
        problems.append(Barrier('NO_SHELTER', path['id'], '全程未见遮蔽点'))
    return problems

def affected_surveys(paths, notices):
    return {
        leg['id']
        for route in paths
        for leg in route['links']
        if leg['id'] in notices
    }
