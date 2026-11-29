from trailaccess.gradient_rank.fusion import rank, cost
from trailaccess.gradient_rank.contracts import TravelCost

def test_scale_invariant_blend():
    # TRAP-50
    data=[TravelCost('甲',100,49,12,4),TravelCost('乙',150,5,9,2)]
    larger=[TravelCost(x.route,x.distance,x.effort*10000,x.pinch,x.peak) for x in data]
    assert [x.score for x in rank(data)]==[x.score for x in rank(larger)]

def test_empty_rank(): assert rank([])==[]

def test_effort_can_beat_distance(): assert rank([TravelCost('甲',100,49,12,4),TravelCost('乙',150,5,9,2)])[0].cost.route=='乙'

def test_ties_use_peak(): assert rank([TravelCost('A',100,8,8,6),TravelCost('B',100,8,8,5)])[0].cost.route=='B'

def test_identical_ranks(): assert rank([TravelCost('A',2,2,2,2),TravelCost('B',2,2,2,2)])[1].distances==(1,1,1)

def test_uphill_effort_increases():
    path={'id':'Y','meters':100,'links':[{'id':'a','grade':5,'meters':100}]}
    assert cost(path,{'a':{'width':160}},{'min_width':100}).effort==35

def test_shortest_route_counterfactual_is_reconciled():
    from trailaccess.gradient_rank.fusion import baseline_gap

    short = TravelCost('short',100,110,26,5.8)
    easy = TravelCost('easy',130,52,20,3.1)
    all_routes = [easy, short]
    assert baseline_gap(all_routes, rank(all_routes)) == {
        'shortest':'short', 'recommended':'easy', 'distance_delta':30,
        'effort_delta':-58, 'width_burden_delta':-6,
    }
