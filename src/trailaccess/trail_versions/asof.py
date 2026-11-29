from collections import Counter
from ..access_profile.contracts import instant
from .contracts import Survey

def snapshot(rows, when):
    latest = {}
    conflicts = set()
    decisions = Counter()
    for record in rows:
        try:
            effective = instant(record['effective'])
            recorded = instant(record['published'])
            if effective > when or recorded > when:
                decisions['未来版本'] += 1
                continue
            survey = Survey.read(record, recorded)
        except (ValueError, TypeError, KeyError):
            decisions['无效测绘'] += 1
            continue
        key = effective, recorded, survey.edition
        prior = latest.get(survey.uid)
        if not prior or key > prior[0]:
            latest[survey.uid] = key, survey
            conflicts.discard(survey.uid)
        elif key == prior[0] and survey != prior[1]:
            conflicts.add(survey.uid)
        else:
            decisions['旧测绘或重复'] += 1
    accepted = [value[1] for uid, value in sorted(latest.items()) if uid not in conflicts]
    decisions['同版冲突'] = len(conflicts)
    return accepted, decisions

def grade_direction(survey, source):
    if source == survey.start:
        return survey.grade
    if source == survey.end and survey.bidirectional:
        return -survey.grade
    raise ValueError('路段不支持该通行方向')

def gate_map(snapshots):
    return {
        'one_way': sum(not section.bidirectional for section in snapshots),
        'sheltered': sum(section.sheltered for section in snapshots),
        'closed': sum(section.closed for section in snapshots),
    }
