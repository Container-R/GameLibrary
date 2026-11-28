"""Scripted lifecycle model; not Android, EGL or GPU execution."""

def trial(wait_for_detach, enforce_generation, in_flight=True):
    log = []
    current = 1
    accepting = True
    pending = None
    detached = set()
    returned = set()
    cross_return = misapplied = 0

    def finish_present():
        nonlocal pending, cross_return
        if pending is not None:
            log.append(f"present-exits g{pending}")
            cross_return += int(pending in returned)
            pending = None

    def detach(g):
        assert pending != g
        detached.add(g)
        log.append(f"detach-and-ack g{g}")

    def callback_returns(g):
        if wait_for_detach:
            assert g in detached
        returned.add(g)
        log.append(f"callback-return g{g}")

    # Explicit gate: let the old backend call enter but not yet exit.
    if in_flight:
        assert accepting
        pending = 1
        log.append("present-enters g1")
    accepting = False
    log.append("close-admission g1")
    if wait_for_detach:
        finish_present()  # An independent controller opens the backend gate.
        detach(1)
        callback_returns(1)
    else:
        callback_returns(1)
        finish_present()
        detach(1)
    assert not accepting and 1 in detached
    current = 2
    accepting = True
    log.append("attach g2")
    job_generation = 1
    if not accepting or (enforce_generation and current != job_generation):
        log.append("drop resize g1")
    else:
        log.append("apply resize from g1 to g2")
        misapplied += int(current != job_generation)
    return (cross_return, misapplied), log


def is_cyclic(edges):
    for start in edges:
        seen = set()
        node = start
        while node in edges:
            if node in seen:
                return True
            seen.add(node)
            node = edges[node]
    return False


def main():
    cases = [
        ("neither", False, False, True, (1, 1)),
        ("generation-only", False, True, True, (1, 0)),
        ("ack-only", True, False, True, (0, 1)),
        ("both", True, True, True, (0, 0)),
        ("idle-generation-only", False, True, False, (0, 0)),
    ]
    for name, ack, gen, pending, expected in cases:
        measured, sequence = trial(ack, gen, pending)
        assert measured == expected, (name, measured)
        print(f"{name}: past_return={measured[0]} wrong_window={measured[1]}")
        print("  " + " -> ".join(sequence))
    independent = is_cyclic({"ui": "renderer", "renderer": "test_gate"})
    coupled = is_cyclic({"ui": "renderer", "renderer": "ui"})
    assert independent is False and coupled is True
    print("wait-graph: independent_gate=no_cycle synchronous_ui=cycle")
    print("PASS")


if __name__ == "__main__":
    main()
