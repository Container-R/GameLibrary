-- Input: one row per confirmed presentation of the chosen gameplay surface.
-- stream is a continuous foreground/target-mode capture segment within a session.
-- seq is contiguous before any telemetry loss and scoped to stream.
WITH ordered AS (
  SELECT build, session, stream, seq, shown_us,
         lag(seq) OVER w AS previous_seq,
         lag(shown_us) OVER w AS previous_us
    FROM present
  WINDOW w AS (
    PARTITION BY build, session, stream ORDER BY seq
  )
), by_session AS (
  SELECT build, session, count(*) AS n,
         sum(CASE WHEN shown_us - previous_us >= :slow_us THEN 1 ELSE 0 END) AS k
    FROM ordered
   WHERE seq = previous_seq + 1 AND shown_us > previous_us
   GROUP BY build, session
)
SELECT roster.build, roster.session, player,
       coalesce(n, 0) AS n, coalesce(k, 0) AS k,
       CASE WHEN capture_ok = 1 AND coalesce(n, 0) >= :min_intervals THEN 1 ELSE 0 END AS eligible
  FROM roster LEFT JOIN by_session USING (build, session)
 ORDER BY roster.build, roster.session;
