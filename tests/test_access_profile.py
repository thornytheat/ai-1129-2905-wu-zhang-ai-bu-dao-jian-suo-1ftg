import pytest
from trailaccess.access_profile.interpret import interpret
from trailaccess.access_profile.contracts import TravelInput

BASE={'origin':' gate ', 'goal':'dock', 'device':'manual','when':'2026-11-29T09:00:00+08:00'}

def test_default_width(): assert interpret(BASE).min_width == 95

def test_endpoint_normalization(): assert interpret(BASE).origin == 'GATE'

def test_offset_conversion(): assert interpret(BASE).when.endswith('01:00:00+00:00')

def test_unknown_device():
    with pytest.raises(TravelInput): interpret(BASE|{'device':'bike'})

def test_grade_safety_limit():
    with pytest.raises(TravelInput): interpret(BASE|{'grade':6.1})

def test_invalid_shelter():
    with pytest.raises(TravelInput): interpret(BASE|{'shelter':'no'})


TIMED = BASE | {'depart': '2026-11-29T09:10:00+08:00',
                'latest_arrival': '2026-11-29T10:00:00+08:00',
                'max_wait': 600, 'pace': 50, 'wait_needs_shelter': False}


def test_departure_defaults_to_query_time():
    assert interpret(BASE).depart == interpret(BASE).when


def test_timing_fields_are_normalized_to_utc():
    request = interpret(TIMED)
    assert request.depart.endswith('01:10:00+00:00')
    assert request.latest_arrival.endswith('02:00:00+00:00')
    assert request.max_wait_seconds == 600
    assert request.pace_m_per_min == 50
    assert request.wait_needs_shelter is False
    assert request.offset_minutes == 480


def test_deadline_before_departure_is_rejected():
    with pytest.raises(TravelInput):
        interpret(TIMED | {'latest_arrival': '2026-11-29T09:00:00+08:00'})


def test_wait_cap_bounds():
    with pytest.raises(TravelInput):
        interpret(BASE | {'max_wait': -1})


def test_wait_shelter_must_be_boolean():
    with pytest.raises(TravelInput):
        interpret(BASE | {'wait_needs_shelter': 'yes'})
