from fractions import Fraction as F
from math import floor

period = F(3)
door_a = F(2)
door_b = F(13, 4)
leaf = F(6, 5)

def phase(x):
    q = x / period
    return q - floor(q)

def x_world(hinge, u, open90):
    # Door rotates in XY exactly one quarter turn. Its local x is u.
    return hinge + (0 if open90 else u)

def display(*v):
    return " ".join(f"{float(x):.3f}" for x in v)

for name, h in [("A", door_a), ("B", door_b)]:
    hinge_closed = phase(x_world(h, 0, False))
    hinge_saved_open = phase(x_world(h, 0, True))
    wall_free_edge = phase(h + leaf)
    free_correct = phase(x_world(h, leaf, False))
    free_bad = phase(x_world(h, leaf, True))
    mid_closed = phase(x_world(h, leaf / 2, False))
    mid_open = phase(x_world(h, leaf / 2, True))
    mid_local_reset = phase(leaf / 2)
    assert hinge_closed == hinge_saved_open
    assert free_correct == wall_free_edge != free_bad
    assert mid_closed != mid_open
    print(name, "hinge (closed/ref-from-open):", display(hinge_closed, hinge_saved_open))
    print(name, "free (wall/closed-ref/open-ref):", display(wall_free_edge, free_correct, free_bad))
    print(name, "mid (live closed/live open/closed-ref both/local-reset):",
          display(mid_closed, mid_open, mid_closed, mid_local_reset))

def weights(n):
    w = [abs(k) ** 2 for k in n]
    return tuple(F(k, sum(w)) for k in w)

assert weights((0, 1, 0)) == (0, 1, 0)
assert weights((-1, 0, 0)) == (1, 0, 0)
print("weights XYZ: live closed", weights((0, 1, 0)), "live open", weights((-1, 0, 0)),
      "closed reference in both poses", weights((0, 1, 0)))
print("PASS")
