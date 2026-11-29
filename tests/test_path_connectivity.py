from trailaccess.path_connectivity.enumerate_paths import search

def edge(uid,a,b,meters,two=True):
    return {'uid':uid,'start':a,'end':b,'meters':meters,'grade':1,'bidirectional':two}

def test_shortest_first():
    surveys = [edge('1','A','B',10),edge('2','B','C',15),edge('3','A','C',27)]
    assert [path.distance for path in search(surveys,'A','C',50)] == [25,27]

def test_oneway_not_enterable(): assert not search([edge('1','A','Z',4,False)],'Z','A',12)

def test_closed_distance_interval(): assert search([edge('1','A','Z',4)],'A','Z',4)[0].distance==4

def test_budget_prunes(): assert not search([edge('1','A','Z',4)],'A','Z',3)

def test_deduplicates_node_visits():
    edges = [edge('1','A','B',3),edge('2','A','C',3),edge('3','C','B',3)]
    assert all(len(path.nodes) == len(set(path.nodes)) for path in search(edges,'A','B',40))

def test_input_sequence_invariant():
    # TRAP-53
    baseline=[edge('1','A','Z',8),edge('2','A','Z',5)]
    extra = edge('3','C','D',6)
    assert search(baseline,'A','Z',20)==search([extra,*reversed(baseline)],'A','Z',20)

def test_reverse_path_changes_the_slope_sign():
    segment = edge('LOW','BOTTOM','TOP',150) | {'grade':6.0}
    outward = search([segment], 'BOTTOM', 'TOP', 150)
    returning = search([segment], 'TOP', 'BOTTOM', 150)
    assert outward[0].links[0].ascending == 6.0
    assert returning[0].links[0].ascending == -6.0
    assert returning[0].distance == outward[0].distance


def test_dijkstra_bound_preserves_parallel_detour():
    road = [edge('SLOW','X','END',30), edge('TURN','X','Y',9), edge('JOIN','Y','END',8)]
    choices = search(road, 'X', 'END', 29)
    assert [choice.identifier for choice in choices] == ['TURN/JOIN']
    assert choices[0].nodes == ('X', 'Y', 'END')
