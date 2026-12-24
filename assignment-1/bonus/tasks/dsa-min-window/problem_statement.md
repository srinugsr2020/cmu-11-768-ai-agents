`min_window("ADOBECODEBANC", "ABC")` should return `"BANC"`, but the function in
`min_window.py` returns a longer window. It also fails when `t` contains
repeated characters (for example `min_window("aa", "aa")` should be `"aa"`).

Fix `min_window` so that `python -m pytest -q` passes. Do not change the tests.
