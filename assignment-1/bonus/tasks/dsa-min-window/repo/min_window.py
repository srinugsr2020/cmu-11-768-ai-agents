from collections import Counter


def min_window(s: str, t: str) -> str:
    """Return the shortest substring of ``s`` containing every character of ``t``
    (with multiplicity), or "" if there is none."""
    if not s or not t:
        return ""
    need = Counter(t)
    missing = len(need)
    left = 0
    best = (0, float("inf"))
    for right, ch in enumerate(s):
        if ch in need:
            need[ch] -= 1
            if need[ch] == 0:
                missing -= 1
        while missing == 0:
            if right - left < best[1] - best[0]:
                best = (left, right)
            out = s[left]
            if out in need:
                need[out] += 1
                if need[out] > 0:
                    missing += 1
            left += 1
            break
    start, end = best
    return "" if end == float("inf") else s[start : end + 1]
