from trailaccess.barrier_screen.inspect import inspect, live_closures

DAT='2026-11-29T05:00:00+00:00'
N={'edge':'A1','issued':'2026-11-28T08:00:00Z','from':'2026-11-29T04:00:00Z','until':'2026-11-29T06:00:00Z','reason':'施工围挡'}
PATH={'id':'A1','links':[{'id':'A1','grade':-5}]}
SURVEY={'A1':{'width':110,'surface':'硬化','closed':False,'sheltered':False}}
REQ={'min_width':110,'max_grade':5,'surface':['硬化'],'must_have_shelter':False}

def test_notice_at_exact_end():
    # TRAP-23
    assert live_closures([N],DAT)=={'A1':['施工围挡']}
    assert live_closures([N],'2026-11-29T06:00:00+00:00')=={}

def test_width_and_grade_equal_limits(): assert inspect(PATH,SURVEY,{},REQ)==[]

def test_steep_descent_fails(): assert inspect(PATH,SURVEY,{},REQ|{'max_grade':4})[0].code=='STEEP'

def test_gravel_fails(): assert inspect(PATH,SURVEY,{},REQ|{'surface':['压实']})[0].code=='SURFACE'

def test_no_shelter_fails_when_required(): assert inspect(PATH,SURVEY,{},REQ|{'must_have_shelter':True})[0].code=='NO_SHELTER'

def test_hidden_future_announcement(): assert not live_closures([N|{'issued':'2026-11-29T05:00:01Z'}],DAT)
