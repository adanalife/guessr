-- What the game already knows about how it is being played, asked out loud.
--
-- Every daily guess is written to `plays` (migrations/0001_initial_schema.sql),
-- so the questions worth
-- asking about play -- how many people, how far they got, which frames are
-- brutal, whether anyone came back -- are queries over a table that already
-- exists rather than a second thing to instrument. Read-only, so
-- `task stats:prod` is safe against production.
--
-- This is the "how did they do" half. The "did anyone visit at all" half is
-- Cloudflare Web Analytics, whose beacon Pages injects at the edge rather than
-- serving from this repo -- so it is absent from web/index.html and present on
-- the deployed page. It counts the people who never guessed, whom nothing here
-- can see.
--
-- Practice rounds are absent by design: /api/score only records a guess that
-- names a date, so everything below is the daily game.

-- Per day: who showed up and how far they got. `finished` is the number that
-- matters -- a player who guessed once and left is counted in `players` too.
--
-- Counting distinct players and not rows: the subquery emits one row per guess
-- with its player's round count beside it, so summing the predicate counts five
-- rows for every player who finished.
SELECT
  date,
  COUNT(DISTINCT player_id) AS players,
  COUNT(*) AS guesses,
  COUNT(DISTINCT CASE WHEN rounds = 5 THEN player_id END) AS finished,
  ROUND(AVG(points), 0) AS avg_points,
  ROUND(AVG(km), 0) AS avg_km
FROM (
  SELECT date, player_id, points, km,
         COUNT(*) OVER (PARTITION BY date, player_id) AS rounds
  FROM plays
  WHERE date <= date('now')
)
GROUP BY date
ORDER BY date DESC
LIMIT 30;

-- Drop-off. How many players reached each round of the five, all-time: the
-- shape of this is whether the game is too long, and round 1 -> round 2 is the
-- steepest cliff a puzzle game has.
SELECT rounds AS reached, COUNT(*) AS players
FROM (
  SELECT date, player_id, COUNT(*) AS rounds
  FROM plays
  WHERE date <= date('now')
  GROUP BY date, player_id
)
GROUP BY rounds
ORDER BY rounds;

-- Retention. Players by how many separate days they have played; the 1 bucket
-- is everyone who tried it once and never came back.
SELECT days_played, COUNT(*) AS players
FROM (
  SELECT player_id, COUNT(DISTINCT date) AS days_played
  FROM plays
  WHERE date <= date('now')
  GROUP BY player_id
)
GROUP BY days_played
ORDER BY days_played;

-- The hardest frames, which is the difficulty ramp being marked by the people
-- playing it rather than by the locatability score that picked them. A round
-- everyone misses by a thousand kilometers is a bad round, not a hard one.
SELECT image, COUNT(*) AS guesses, ROUND(AVG(km), 0) AS avg_km, ROUND(AVG(points), 0) AS avg_points
FROM plays
WHERE date <= date('now')
GROUP BY image
HAVING guesses >= 3
ORDER BY avg_km DESC
LIMIT 10;

-- The best days anyone has had. The daily board ranks one date; this ranks every
-- date against every other, so it is the all-time high score rather than today's
-- leader. `rounds` is here to read the total honestly -- a day short of five is
-- an unfinished game, not a bad one.
--
-- `player` follows the same rule the boards do (server/leaderboard.py): the name
-- an operator gave them, else the last one they drew for themselves. `note` is
-- the half no endpoint serves, and this is the only place it is ever read.
--
-- player_id is the last column because it is the widest and the least read --
-- but it is the one to copy, since naming somebody is
-- `task player:prod ID=<that> NAME=... NOTE=...`.
SELECT date,
       SUM(points) AS total,
       COUNT(*) AS rounds,
       COALESCE(
         (SELECT n.alias FROM players n WHERE n.player_id = p.player_id),
         (SELECT h.handle FROM plays h
           WHERE h.player_id = p.player_id AND h.handle IS NOT NULL
           ORDER BY h.played_at DESC, h.rowid DESC LIMIT 1)) AS player,
       (SELECT n.note FROM players n WHERE n.player_id = p.player_id) AS note,
       p.player_id
FROM plays p
WHERE date <= date('now')
GROUP BY date, p.player_id
ORDER BY total DESC
LIMIT 10;

-- Think time. Per day, how long a guess took on average and how fast the
-- quickest one under five miles was, in seconds, over the plays whose client
-- sent a time -- `timed` says how many that is, since earlier plays and older
-- clients have none. An average rather than a median because SQLite has no
-- median, and a tab left open overnight drags it, so read it beside `timed`.
--
-- The time is client-reported, so it is a statistic and never a ranking. It is
-- also a tell: `sub_second` counts guesses that landed within five miles less
-- than a second after the clip went up, which is a script holding the answer
-- rather than a person who watched the clip.
SELECT date,
       COUNT(elapsed_ms) AS timed,
       ROUND(AVG(elapsed_ms) / 1000.0, 1) AS avg_s,
       ROUND(MIN(CASE WHEN km < 8.05 THEN elapsed_ms END) / 1000.0, 1) AS fastest_close_s,
       COUNT(CASE WHEN km < 8.05 AND elapsed_ms < 1000 THEN 1 END) AS sub_second
FROM plays
WHERE date <= date('now')
GROUP BY date
ORDER BY date DESC
LIMIT 30;

-- The way to the stream. Per UTC day, how many times the About panel was
-- opened and how many clicks each stream link got, beside the day's players
-- (by game date, so the two can sit a few hours apart) -- whether the game
-- sends anyone to the stream. Counts of events, not of people: one player
-- opening the panel three times is three.
SELECT e.day,
       (SELECT COUNT(DISTINCT player_id) FROM plays WHERE date = e.day) AS players,
       SUM(CASE WHEN e.kind = 'about' THEN e.n ELSE 0 END) AS about_opens,
       SUM(CASE WHEN e.kind = 'twitch' THEN e.n ELSE 0 END) AS twitch_clicks,
       SUM(CASE WHEN e.kind = 'youtube' THEN e.n ELSE 0 END) AS youtube_clicks
FROM page_events e
GROUP BY e.day
ORDER BY e.day DESC
LIMIT 30;
