"""Synthetic reward grants in one SQLite file; no network or real account."""
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

DDL = """
CREATE TABLE claims(
    receipt INTEGER PRIMARY KEY,
    player TEXT NOT NULL, event TEXT NOT NULL,
    period TEXT NOT NULL, slot TEXT NOT NULL,
    granted INTEGER NOT NULL CHECK(granted > 0),
    UNIQUE(player, event, period, slot)
);
CREATE TABLE wallet(player TEXT PRIMARY KEY NOT NULL, balance INTEGER NOT NULL);
INSERT INTO wallet VALUES('demo',0);
"""
CREATE = """
INSERT INTO claims(player,event,period,slot,granted)
VALUES(?,?,?,?,?)
ON CONFLICT(player,event,period,slot) DO NOTHING
RETURNING receipt, granted
"""
READ = """
SELECT receipt,granted FROM claims
WHERE player=? AND event=? AND period=? AND slot=?
"""
WALLET = "UPDATE wallet SET balance=balance+? WHERE player=?"


def begin(db):
    db.execute("BEGIN IMMEDIATE")


def reserve(db, key, reward):
    # Consume all RETURNING rows before COMMIT; no receipt is published yet.
    rows = db.execute(CREATE, (*key, reward)).fetchall()
    return rows[0] if rows else None


def grant(db, key, reward, failure=None):
    begin(db)
    try:
        result = reserve(db, key, reward)
        if result is None:
            result = db.execute(READ, key).fetchone()
            assert result is not None
            outcome = "existing"
        else:
            if failure == "pre":
                raise InterruptedError("before inventory update")
            if db.execute(WALLET, (result[1], key[0])).rowcount != 1:
                raise RuntimeError("wallet missing")
            outcome = "new"
        db.commit()
    except BaseException:
        db.rollback()
        raise
    if failure == "post":
        raise ConnectionError("committed; response lost")
    return outcome, result


def report(label, db, report_result=None):
    count = db.execute("SELECT count(*) FROM claims").fetchone()[0]
    balance = db.execute("SELECT balance FROM wallet WHERE player='demo'").fetchone()[0]
    print(f"{label},{report_result or '-'},{count},{balance}")
    return count,balance


def main():
    print("SQLite " + sqlite3.sqlite_version)
    print("case,result,receipt_rows,balance")
    with TemporaryDirectory() as temp:
        path = Path(temp) / "game.sqlite"
        a = sqlite3.connect(path, timeout=0, isolation_level=None)
        b = sqlite3.connect(path, timeout=0, isolation_level=None)
        a.executescript(DDL)
        p1 = ("demo","festival","2026-11-29","daily")
        p2 = ("demo","festival","2026-11-30","daily")
        try:
            grant(a,p1,10,"pre")
        except InterruptedError:
            obs_pre = report("rollback_before_inventory", b)
            assert obs_pre == (0,0)
        try:
            grant(b,p1,10,"post")
        except ConnectionError:
            obs_post = report("commit_response_lost", a)
            assert obs_post == (1,10)
        # Different devices/attempts are deliberately not part of the SQL identity.
        status, rec = grant(a,p1,99)
        assert (status,rec) == ("existing",(1,10))
        obs_p1 = report("retry_different_attempt_and_catalog", b, "existing:1/10")
        assert obs_p1 == (1,10)

        # Hold one write while the other connection tries to start one.
        begin(a)
        rec2 = reserve(a,p2,12)
        assert rec2 == (2,12)
        try:
            grant(b,p2,12)
        except sqlite3.OperationalError as exc:
            assert exc.sqlite_errorcode == sqlite3.SQLITE_BUSY
            obs_busy = report("second_writer_busy_before_commit", b)
            assert obs_busy == (1,10)
        else:
            raise AssertionError("expected SQLITE_BUSY")
        if a.execute(WALLET, (rec2[1],p2[0])).rowcount != 1:
            raise RuntimeError("wallet missing")
        a.commit()
        obs_p2 = report("next_period_committed", b, "new:2/12")
        assert obs_p2 == (2,22)
        obs_retry2 = grant(b,p2,12)
        assert obs_retry2 == ("existing",(2,12))
        obs_read2 = report("retry_after_busy", b, "existing:2/12")
        assert obs_read2 == (2,22)
        a.close()
        b.close()


if __name__ == "__main__":
    main()
