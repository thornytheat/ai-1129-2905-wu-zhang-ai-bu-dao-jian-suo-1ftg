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
