from workflows import success_rate
def test_all_success():
    assert success_rate([(200, 100), (201, 200), (200, 300)]) == 100

def test_all_fail():
    assert success_rate([(500, 100), (None, -1), (503, 180)]) == 0

def test_empty():
    assert success_rate([]) is None

def test_mixed():
    assert success_rate([(200, 100), (503, 180)]) == 50
