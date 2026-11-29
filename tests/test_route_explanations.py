import pytest
from trailaccess.route_explanations.assess import quality, outcome, dcg

def test_no_positive_is_undefined():
    # TRAP-43
    assert quality({'a':0},['a'],5)=={'state':'缺少正例','ndcg':None,'hit':None}

def test_best_order_normalizes_to_one(): assert quality({'a':3,'b':2},['a','b'],2)['ndcg']==1

def test_duplicate_not_awarded_twice(): assert quality({'a':3,'b':2},['a','a'],2)['ndcg']==pytest.approx(dcg([3])/dcg([3,2]))

def test_second_position_is_discounted(): assert quality({'a':3},['b','a'],2)['ndcg']==pytest.approx(.6309297536)

def test_filter_distinct_from_unreachable(): assert outcome([],{ 'foo':['窄']},1).startswith('查到路线，均触发通行限制')

def test_blocked_reason_names_a_route_and_issue():
    text = outcome([], {'A/B': ['窄', '封闭']}, 1)
    assert 'A/B' in text and '窄' in text

def test_no_candidate_route_is_reported_as_unreachable():
    assert outcome([], {}, 0) == '当前入口、终点和距离范围内无路线'

def test_labeled_known_miss(): assert quality({'a':1},['b'],10)['ndcg']==0

def test_receipt_replays_the_exact_survey_revision_and_distance():
    from trailaccess.route_explanations.assess import route_proof
    from trailaccess.route_explanations.contracts import RouteCard

    row = RouteCard('R','南门',50,4,23,.8,1,124)
    paths = {'R':{'links':[{'id':'SEG','grade':-4.0,'meters':50}]}}
    revisions = [{'uid':'SEG','edition':7,'recorded':'2026-11-29','width':124}]
    assert route_proof([row],paths,revisions)['R'][0] == {
        'section':'SEG','survey_edition':7,'survey_recorded':'2026-11-29',
        'width_cm':124,'signed_grade_pct':-4.0,'length_m':50,
    }
    with pytest.raises(ValueError):
        route_proof([RouteCard('R','南门',51,4,23,.8,1,124)],paths,revisions)
