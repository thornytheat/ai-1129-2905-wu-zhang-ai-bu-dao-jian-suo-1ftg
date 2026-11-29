from datetime import datetime, timedelta

from trailaccess.itinerary.timeline import visible_windows, sheltered_nodes, plan
from trailaccess.itinerary.contracts import Blockage, Schedule, seconds_between

DAY = '2026-11-29'
BASE = {
    'depart': f'{DAY}T09:00:00+08:00',
    'pace_m_per_min': 60.0,
    'max_wait_seconds': 900,
    'wait_needs_shelter': True,
    'latest_arrival': None,
    'offset_minutes': 480,
}


def iso(hour, minute=0, second=0):
    return datetime.fromisoformat(f'{DAY}T{hour:02d}:{minute:02d}:{second:02d}+08:00').astimezone(
        __import__('datetime').timezone.utc).isoformat()


def edge(uid, a, b, meters=120, **extra):
    row = {'uid': uid, 'start': a, 'end': b, 'meters': meters, 'grade': 1.0,
           'bidirectional': True, 'sheltered': False, 'width': 160, 'surface': '硬化',
           'closed': False, 'edition': 1, 'recorded': iso(8)}
    row.update(extra)
    return row


def notice(uid, issued, begins, ends, reason='施工'):
    return {'edge': uid, 'issued': issued, 'from': begins, 'until': ends, 'reason': reason}


def path(*links):
    nodes = [links[0].split('/')[0]]
    return {'id': '/'.join(links), 'nodes': ['A', 'B', 'C'][:len(links) + 1],
            'links': [{'id': uid, 'grade': 0, 'meters': 120} for uid in links], 'meters': 120 * len(links)}


REQ = dict(BASE)


def test_passage_overlapping_closure_is_not_walkable():
    # 通行时段 [09:00,09:02] 与公告 [09:01,09:05) 重叠，必须等到 09:05 才可进入。
    surveys = [edge('L', 'A', 'B', meters=120, sheltered=True)]
    windows, _ = visible_windows(
        [notice('L', issued=iso(7), begins=iso(9, 1), ends=iso(9, 5))], iso(9))
    outcome = plan(path('L'), surveys, windows, REQ | {'max_wait_seconds': 0})
    assert isinstance(outcome, Blockage)
    assert outcome.code == 'WAIT_LIMIT'
    # 放开等候限额后可以等 5 分钟再走，进入时刻落在公告结束后。
    allowed = plan(path('L'), surveys, windows, REQ | {'max_wait_seconds': 600})
    assert isinstance(allowed, Schedule)
    assert allowed.legs[0].enter == iso(9, 5)


def test_wait_is_capped_and_reports_where_it_sticks():
    surveys = [edge('L', 'A', 'B', meters=120, sheltered=True)]
    windows, _ = visible_windows(
        [notice('L', issued=iso(7), begins=iso(9), ends=iso(9, 30))], iso(9))
    outcome = plan(path('L'), surveys, windows, REQ | {'max_wait_seconds': 300})
    assert isinstance(outcome, Blockage)
    assert outcome.code == 'WAIT_LIMIT'
    assert 'A' in outcome.display()


def test_sheltered_wait_uses_the_budget_and_then_moves():
    surveys = [edge('L', 'A', 'B', meters=60, sheltered=True)]
    windows, _ = visible_windows(
        [notice('L', issued=iso(7), begins=iso(9), ends=iso(9, 10))], iso(9))
    outcome = plan(path('L'), surveys, windows, REQ)
    assert isinstance(outcome, Schedule)
    assert outcome.total_wait_seconds == 600
    assert outcome.legs[0].enter == iso(9, 10)
    assert outcome.legs[0].wait_seconds == 600


def test_uncovered_junction_cannot_pause_for_reopening():
    surveys = [edge('L', 'A', 'B', meters=60)]
    windows, _ = visible_windows(
        [notice('L', issued=iso(7), begins=iso(9), ends=iso(9, 10))], iso(9))
    outcome = plan(path('L'), surveys, windows, REQ)
    assert isinstance(outcome, Blockage)
    assert outcome.code == 'UNSHELTERED_WAIT'


def test_covered_wait_is_allowed_when_rule_disabled():
    surveys = [edge('L', 'A', 'B', meters=60)]
    windows, _ = visible_windows(
        [notice('L', issued=iso(7), begins=iso(9), ends=iso(9, 10))], iso(9))
    outcome = plan(path('L'), surveys, windows, REQ | {'wait_needs_shelter': False})
    assert isinstance(outcome, Schedule)
    assert outcome.total_wait_seconds == 600


def test_late_arrival_is_rejected_with_headroom_explained():
    surveys = [edge('L', 'A', 'B', meters=600, sheltered=True)]  # 10 分钟
    outcome = plan(path('L'), surveys, {}, REQ | {'latest_arrival': iso(9, 5)})
    assert isinstance(outcome, Blockage)
    assert outcome.code == 'LATE_ARRIVAL'
    assert '5 分 00 秒' in outcome.display()


def test_arrival_headroom_and_wait_remaining_are_tracked():
    surveys = [edge('L', 'A', 'B', meters=60, sheltered=True)]
    windows, _ = visible_windows(
        [notice('L', issued=iso(7), begins=iso(9), ends=iso(9, 4))], iso(9))
    outcome = plan(path('L'), surveys, windows,
                   REQ | {'latest_arrival': iso(9, 30), 'max_wait_seconds': 900})
    assert isinstance(outcome, Schedule)
    assert outcome.total_wait_seconds == 240
    assert outcome.wait_remaining_seconds == 660
    assert outcome.arrival_headroom_seconds == seconds_between(outcome.arrive, iso(9, 30))


def test_announcement_issued_after_replay_time_is_hidden():
    surveys = [edge('L', 'A', 'B', meters=60, sheltered=True)]
    windows, skipped = visible_windows(
        [notice('L', issued=iso(9, 30), begins=iso(9), ends=iso(9, 40))], iso(9))
    assert windows == {}
    assert skipped == 1
    outcome = plan(path('L'), surveys, windows, REQ)
    assert isinstance(outcome, Schedule)
    assert outcome.total_wait_seconds == 0


def test_later_replay_recomputes_new_walkable_route():
    # 公告在 09:20 发布、封 09:05–09:50。约定出发 09:00 的回放看不到它；
    # 约定出发改成 09:30 后公告可见，同一路径因需等 20 分钟而超限。
    surveys = [edge('L', 'A', 'B', meters=60, sheltered=True)]
    records = [notice('L', issued=iso(9, 20), begins=iso(9, 5), ends=iso(9, 50))]
    early, skipped = visible_windows(records, iso(9))
    assert early == {} and skipped == 1
    assert isinstance(plan(path('L'), surveys, early, REQ), Schedule)
    later, skipped = visible_windows(records, iso(9, 30))
    assert later and skipped == 0
    recomputed = plan(path('L'), surveys, later, dict(REQ, depart=iso(9, 30)))
    assert isinstance(recomputed, Blockage)
    assert recomputed.code == 'WAIT_LIMIT'


def test_closure_with_no_remaining_open_window_blocks():
    # 公告在可接受等候内等到结束、但第二段又迎面封住，需说明卡点。
    surveys = [edge('L', 'A', 'B', meters=60, sheltered=True),
               edge('M', 'B', 'C', meters=60, sheltered=True)]
    windows, _ = visible_windows(
        [notice('L', issued=iso(7), begins=iso(9), ends=iso(9, 2)),
         notice('M', issued=iso(7), begins=iso(9, 2), ends=iso(9, 40))], iso(9))
    outcome = plan(path('L', 'M'), surveys, windows, REQ | {'max_wait_seconds': 300})
    assert isinstance(outcome, Blockage)
    assert outcome.section == 'M'
    assert outcome.node == 'B'


def test_sheltered_nodes_from_any_sheltered_segment():
    surveys = [edge('S', 'WILLOW', 'POND', sheltered=True), edge('T', 'POND', 'BIRD')]
    assert sheltered_nodes(surveys) == {'WILLOW', 'POND'}
