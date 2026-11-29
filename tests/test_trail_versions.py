from trailaccess.trail_versions.asof import snapshot, grade_direction

BEFORE='2026-11-28T00:00:00+00:00'
WHEN='2026-11-29T00:00:00+00:00'
ROW={'id':'C1','rev':1,'from':'A','to':'B','meters':68,'width':130,'grade':-4,'surface':'硬化','published':BEFORE,'effective':BEFORE}

def test_future_survey_does_not_change_rank_snapshot():
    # TRAP-42
    later=ROW|{'rev':2,'width':50,'published':'2026-11-30T00:00:00Z'}
    assert snapshot([ROW,later],WHEN)[0] == snapshot([ROW],WHEN)[0]

def test_same_edition_conflict(): assert snapshot([ROW,ROW|{'width':90}],WHEN)[1]['同版冲突']==1

def test_future_effective(): assert not snapshot([ROW|{'effective':'2027-01-01T00:00:00Z'}],WHEN)[0]

def test_reverse_grade(): assert grade_direction(snapshot([ROW],WHEN)[0][0],'B') == 4

def test_malformed_survey(): assert snapshot([ROW|{'meters':0}],WHEN)[1]['无效测绘']==1

def test_latest_accepted(): assert snapshot([ROW,ROW|{'rev':2}],WHEN)[0][0].edition==2
