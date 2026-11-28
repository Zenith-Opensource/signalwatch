from workflows import calculate_uptime


def test_all_checks_successful():
    assert calculate_uptime([True, True, True]) == 100.0


def test_some_checks_failed():
    assert calculate_uptime([True, True, False, True]) == 75.0


def test_all_checks_failed():
    assert calculate_uptime([False, False]) == 0.0


def test_no_checks():
    assert calculate_uptime([]) is None