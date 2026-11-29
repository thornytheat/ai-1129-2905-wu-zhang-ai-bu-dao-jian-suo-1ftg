from trailaccess.gradient_rank.contracts import TravelCost
from trailaccess.gradient_rank.fusion import rank
from trailaccess.gradient_rank.timing import margin, order_by_buffer, tradeoff
from trailaccess.itinerary.contracts import LegTime, Schedule


def schedule(arrive, deadline, wait_used=0, wait_cap=900):
    leg = LegTime('L', 'A', 'B', '2026-11-29T01:00:00+00:00', arrive, wait_used, 100)
    return Schedule('2026-11-29T01:00:00+00:00', arrive, 60.0, deadline,
                    wait_used, wait_cap, (leg,))


def test_margin_uses_the_tighter_of_arrival_and_wait():
    row = schedule('2026-11-29T01:10:00+00:00', '2026-11-29T01:20:00+00:00', wait_used=600)
    value = margin(row, {})
    assert value['arrival_headroom_seconds'] == 600
    assert value['wait_remaining_seconds'] == 300
    assert value['buffer_seconds'] == 300


def test_no_deadline_means_buffer_is_wait_only():
    row = schedule('2026-11-29T01:10:00+00:00', None, wait_used=0)
    assert margin(row, {}) == {'arrival_headroom_seconds': None,
                               'wait_remaining_seconds': 900,
                               'wait_used_seconds': 0,
                               'buffer_seconds': 900}


def test_order_by_buffer_keeps_effort_order_without_deadline():
    costs = [TravelCost('short', 100, 110, 26, 5.8), TravelCost('easy', 130, 52, 20, 3.1)]
    ranked = rank(costs)
    assert [item.cost.route for item in order_by_buffer(ranked, {}, {'latest_arrival': None})] == \
           [item.cost.route for item in ranked]


def test_order_by_buffer_prefers_more_headroom_under_deadline():
    costs = [TravelCost('short', 100, 110, 26, 5.8), TravelCost('easy', 130, 52, 20, 3.1)]
    ranked = rank(costs)
    assert ranked[0].cost.route == 'easy'  # 省力首选
    schedules = {
        'short': schedule('2026-11-29T01:12:00+00:00', '2026-11-29T01:30:00+00:00'),
        'easy': schedule('2026-11-29T01:20:00+00:00', '2026-11-29T01:30:00+00:00'),
    }
    ordered = order_by_buffer(ranked, schedules, {'latest_arrival': '2026-11-29T01:30:00+00:00'})
    assert [item.cost.route for item in ordered] == ['short', 'easy']


def test_tradeoff_records_the_conflict():
    costs = [TravelCost('short', 100, 110, 26, 5.8), TravelCost('easy', 130, 52, 20, 3.1)]
    ranked = rank(costs)
    schedules = {
        'short': schedule('2026-11-29T01:12:00+00:00', '2026-11-29T01:30:00+00:00'),
        'easy': schedule('2026-11-29T01:20:00+00:00', '2026-11-29T01:30:00+00:00'),
    }
    ordered = order_by_buffer(ranked, schedules, {'latest_arrival': '2026-11-29T01:30:00+00:00'})
    gap = tradeoff(ranked, ordered, schedules, {'latest_arrival': '2026-11-29T01:30:00+00:00'})
    assert gap['aligned'] is False
    assert gap['effort_first'] == 'easy'
    assert gap['margin_first'] == 'short'
    assert gap['buffer_gain_seconds'] == 300


def test_tradeoff_aligned_when_same_route():
    costs = [TravelCost('only', 100, 10, 5, 3)]
    ranked = rank(costs)
    schedules = {'only': schedule('2026-11-29T01:10:00+00:00', '2026-11-29T01:30:00+00:00')}
    ordered = order_by_buffer(ranked, schedules, {'latest_arrival': '2026-11-29T01:30:00+00:00'})
    gap = tradeoff(ranked, ordered, schedules, {'latest_arrival': '2026-11-29T01:30:00+00:00'})
    assert gap['aligned'] is True
    assert gap['buffer_gain_seconds'] == 0
