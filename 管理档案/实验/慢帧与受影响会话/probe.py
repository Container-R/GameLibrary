from pathlib import Path
import sqlite3

root = Path(__file__).resolve().parent
db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE roster (
  build TEXT, session TEXT, player TEXT, capture_ok INTEGER,
  PRIMARY KEY (build, session)
);
CREATE TABLE present (
  build TEXT, session TEXT, stream INTEGER, seq INTEGER, shown_us INTEGER,
  PRIMARY KEY (build, session, stream, seq)
);
""")

def session(build, name, player, n, k):
    db.execute("INSERT INTO roster VALUES(?,?,?,1)", (build, name, player))
    shown = 0
    for seq in range(n + 1):
        if seq:
            shown += 50_000 if seq <= k else 16_000
        db.execute("INSERT INTO present VALUES(?,?,1,?,?)",(build, name, seq, shown))

for build, slow_counts in [("A", (180, 25, 0, 0)), ("B", (12, 30, 30, 25))]:
    for name, player, n, k in zip("LSUV", ("p1", "p1", "p2", "p3"), (600,100,100,100), slow_counts):
        session(build, name, player, n, k)
    db.execute("INSERT INTO roster VALUES(?, 'W', 'p4', 0)", (build,))
    db.executemany("INSERT INTO present VALUES(?, 'W', ?, ?, ?)", [
        (build, 1, 0, 0), (build, 1, 2, 100_000), (build, 2, 0, 800_000),
    ])

print("SQLite", sqlite3.sqlite_version)
rows = db.execute((root / "rollup.sql").read_text(),
                  {"slow_us":50_000, "min_intervals":100}).fetchall()
for row in rows:
    print(*row)
for build, expected in [("A", (205, 1, 2, 1)), ("B", (97, 2, 4, 2))]:
    subset = [r for r in rows if r[0] == build]
    assert [r[3:6] for r in subset if r[1] == "W"] == [(0,0,0)]
    good = [r for r in subset if r[5]]
    n = sum(r[3] for r in good)
    k = sum(r[4] for r in good)
    slow = [r for r in good if 4 * r[4] > r[3]]
    any_slow = [r for r in good if r[4] > 0]
    impacted = len({r[2] for r in slow})
    assert (n,k,len(slow),len(any_slow),impacted) == (900,*expected)
    print(f"{build}: intervals={k}/{n} ({k/n:.2%}) "
          f"slow_sessions={len(slow)}/{len(good)} any_slow={len(any_slow)}/{len(good)} "
          f"impacted_players={impacted}/{len({r[2] for r in good})} "
          f"coverage={len(good)}/{len(subset)}")
print("PASS")
