"""Deterministic timing fixture. Not navmesh, visibility, or player simulation."""
from fractions import Fraction as F
import csv
import sys

# ID, complete route metres (None for partial), first visible metre marker,
# actual commit seconds after beat, spawn visible to a relevant view, prefix m.
CASES = [
    ("early_reveal", F(12), F(6), F(0), False, None),
    ("late_reveal", F(12), F(10), F(0), False, None),
    ("late_reveal_delayed", F(12), F(10), F(1), False, None),
    ("shortcut", F("4.5"), F("0.3"), F(0), False, None),
    ("detour", F(30), F(9), F(0), False, None),
    ("partial_locked", None, None, F(0), False, F(2)),
    ("delayed_commit", F(12), F(6), F(2), False, None),
    ("visible_to_second_view", F(12), F(6), F(0), True, None),
]
SPEED = F(3)
STARTUP = F("0.5")
FIRST, LAST = F(4), F(6)
MIN_WARNING = F("1.2")


def estimate(case):
    name, route, marker, commit, visible, prefix = case
    if visible or route is None:
        return (name, commit, route, marker, prefix, None, None, None,
                False, False, "visible" if visible else "partial")
    assert 0 <= marker <= route
    cue, contact = (commit + STARTUP + distance / SPEED for distance in (marker, route))
    warning = contact - cue
    in_window = FIRST <= contact <= LAST
    adequate = warning >= MIN_WARNING
    return (name, commit, route, marker, prefix, cue, contact, warning,
            in_window, adequate, "timed")


def main():
    rows = {case[0]: estimate(case) for case in CASES}
    assert rows["early_reveal"][6:10] == (F("4.5"), F(2), True, True)
    assert rows["late_reveal"][6:10] == (F("4.5"), F(2, 3), True, False)
    assert rows["late_reveal_delayed"][6:10] == (F("5.5"), F(2, 3), True, False)
    assert rows["partial_locked"][6] is None
    assert rows["visible_to_second_view"][10] == "visible"
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow("case commit_s route_m reveal_m partial_m cue_s contact_s warning_s contact_ok warning_ok status".split())
    for row in rows.values():
        w.writerow(f"{float(x):.6f}" if isinstance(x, F) else "" if x is None else x for x in row)


if __name__ == "__main__":
    main()
