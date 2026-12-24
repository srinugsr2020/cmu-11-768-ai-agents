from min_window import min_window


def test_classic():
    assert min_window("ADOBECODEBANC", "ABC") == "BANC"


def test_repeated_characters():
    assert min_window("aa", "aa") == "aa"
    assert min_window("aab", "aab") == "aab"


def test_missing():
    assert min_window("a", "aa") == ""
    assert min_window("", "a") == ""
