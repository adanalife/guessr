"""GET /api/leaderboard?board=daily[&date=YYYY-MM-DD] | board=monthly[&month=YYYY-MM]
| board=best -- the boards, for the Twitch overlay to render.

A read the stream pulls rather than a write the game pushes: the cluster tripbot
runs in has no inbound path, and a leaderboard is not a reason to open one.

A request naming no period gets the newest board with anyone on it: the running
month until someone plays in it, the previous month before that; the last closed
date, or the last one anyone played. `period` in the response is the one served,
and is what every caller labels the board with. A period named outright is served
as named, empty included.

`params` is the query string as a mapping; returns (status, body, headers).
"""

import datetime as dt
import json

from server import rules

# The overlay renders five rows; ten leaves the bot room to filter or re-rank
# without a second request. Also the deepest rank /api/guesses resolves.
ROWS = 10

# A live board changes when a play lands and the bot polls on its own timer, so a
# minute of cache costs nothing. A board asked for by date or by a finished month
# can never change again, so it gets an hour.
CACHE = {"cache-control": "public, max-age=60"}
DATED_CACHE = {"cache-control": "public, max-age=3600"}

# What renders for a play carrying no name. The score still counts and places, so
# a board is never short a row.
PLACEHOLDER = "anonymous"


def name_expr(player: str) -> str:
    """What to call a player, as one SQL expression every query that renders a
    name is built from: an operator alias wins, failing that the last name the
    player drew. `player` is the SQL naming the id -- a column, or a numbered
    parameter, since it appears twice.

    Both halves are point lookups (`players` by primary key, `plays` by
    `plays_by_player_recent`), cheap enough to select per board row.
    `handle IS NOT NULL` so one nameless play does not blank a name the player
    still has; played_at is second-resolution, so rowid breaks a tie by insert
    order."""
    return f"""COALESCE(
    (SELECT n.alias FROM players n WHERE n.player_id = {player}),
    (SELECT h.handle
       FROM plays h
      WHERE h.player_id = {player} AND h.handle IS NOT NULL
      ORDER BY h.played_at DESC, h.rowid DESC
      LIMIT 1))"""


def in_month(param: str) -> str:
    """The SQL test that a YYYY-MM-DD date falls in the month `param` names
    (YYYY-MM), as a range so it seeks an index on the date. A LIKE prefix reads
    the same but scans every play: SQLite only rewrites LIKE into a range
    under a case-insensitive index. `param` is numbered, since it appears
    twice."""
    return f"BETWEEN {param} || '-01' AND {param} || '-31'"


# The prod smoke run's games, told apart from a person's by the pin smoke.sh
# always drops (exactly 40, -100, a point no hand lands on). It plays every day,
# so left in it heads a quiet day's board and keeps `served` from stepping back
# past a day only it played. IS rather than =, so a play from before guesses
# were stored (NULL coordinates) still counts.
def real(alias: str = "p") -> str:
    """The SQL test that a play is a person's, not the smoke run's."""
    return f"NOT ({alias}.guess_lat IS 40 AND {alias}.guess_lng IS -100)"


def query(span: str, named: bool = True) -> str:
    """The daily and monthly boards: sum a player's points across a span, best
    first. The span is the only difference -- `= ?` for a day, `in_month` for a
    month. The player_id tiebreak is what lets a rank name the same player twice.
    `named=False` skips the name lookup, for a board read only for its order."""
    name = f",\n         {name_expr('p.player_id')} AS name" if named else ""
    return f"""
  SELECT p.player_id,
         SUM(p.points) AS points{name}
    FROM plays p
   WHERE p.date {span} AND {real()}
   GROUP BY p.player_id
   ORDER BY points DESC, p.player_id
   LIMIT ?"""


DAILY = query("= ?")
MONTHLY = query(in_month("?1"))

# The best single days ever played: one row per player per closed date, so a
# player can hold several places. Open dates are left out for the same reason
# the daily board refuses them -- their totals still move. Ranking them reads
# every play there is, so it goes through `cached`, and the names, which can
# change at any time, are a separate read.
BEST = f"""
  SELECT p.player_id,
         p.date,
         SUM(p.points) AS points
    FROM plays p
   WHERE p.date <= ? AND {real()}
   GROUP BY p.date, p.player_id
   ORDER BY points DESC, p.date, p.player_id
   LIMIT ?"""
BEST_TTL = dt.timedelta(hours=1)

# The names of a JSON array of player ids, leaving out an id with no plays: one
# a link merge has folded into another.
NAMES = f"""
  SELECT j.value AS player_id, {name_expr("j.value")} AS name
    FROM json_each(?) j
   WHERE EXISTS (SELECT 1 FROM plays p WHERE p.player_id = j.value)"""

# The board each row's `prev` rank is read from: the day before, or the running
# month without its newest closed day and anything still open. Deep enough that
# a player just off yesterday's top ROWS reads as moved rather than new.
# shortcut: a player below PREV_ROWS yesterday reads as new; raise it if boards
# ever grow that long.
PREV_ROWS = 1000
PREV_DAILY = query("= ?", named=False)
PREV_MONTHLY = query(in_month("?1") + " AND p.date < ?2", named=False)

# A previous board reads closed dates only, which no play can land on; a link
# merge moving a player's plays is the one write that reorders it, and a minute
# late is the same staleness the response's own max-age already allows.
PREV_TTL = dt.timedelta(seconds=60)

# Board reads kept between requests, as (expiry, rows). Keyed on the query and
# its arguments, so a new cutoff is a new entry.
# shortcut: per-isolate cache, each isolate pays one aggregate per window; move to the Cache API if board traffic outgrows that
BOARD_CACHE: dict[tuple, tuple[dt.datetime, list[dict]]] = {}


async def cached(db, ttl: dt.timedelta, now, *read) -> list[dict]:
    """`db.fetchall(*read)`, kept for `ttl`. Callers must not change the rows."""
    at = now or dt.datetime.now(dt.UTC)
    hit = BOARD_CACHE.get(read)
    if hit and at < hit[0]:
        return hit[1]
    for key in [k for k, (expiry, _) in BOARD_CACHE.items() if at >= expiry]:
        del BOARD_CACHE[key]
    results = await db.fetchall(*read)
    BOARD_CACHE[read] = (at + ttl, results)
    return results


# The newest date a person played, at or before a cutoff. plays_by_date_points
# makes it a seek.
LATEST_PLAYED = (
    f"SELECT MAX(p.date) AS date FROM plays p WHERE p.date <= ? AND {real()}"
)


def span(
    board: str, params, now=None, open_ok: bool = False
) -> tuple[str | None, dict, str | None]:
    """Which span a request asks for, as (period, cache, error). Shared with
    /api/guesses so a drilldown resolves its rank against exactly the board the
    caller is looking at.

    A date at or past the close is refused rather than served: an open date's
    standings reorder while on screen, and refusing is the only way a caller can
    tell "not finished" from "nobody played" (a closed date with empty rows). A
    month has no closing rule; only one that has not started is refused.

    `open_ok` serves a daily date that has not closed, on a minute's cache. It is
    for the owner's surfaces only, which already read an open date's plays."""
    date, month = params.get("date"), params.get("month")

    if board == "daily":
        if month is not None:
            return None, CACHE, "month applies to the monthly board only"
        if date is None:
            return rules.last_closed_date(now), CACHE, None
        if not rules.is_calendar_date(date):
            return None, CACHE, "date must be YYYY-MM-DD"
        if date > rules.last_closed_date(now):
            if open_ok:
                return date, CACHE, None
            return None, CACHE, "date has not closed yet"
        return date, DATED_CACHE, None

    if date is not None:
        return None, CACHE, "date applies to the daily board only"
    running = rules.month_of(now)
    if month is None:
        return running, CACHE, None
    if not rules.MONTH.fullmatch(month):
        return None, CACHE, "month must be YYYY-MM"
    if month > running:
        return None, CACHE, "month has not started yet"
    return month, CACHE if month == running else DATED_CACHE, None


async def served(
    db, board: str, params, now=None, open_ok: bool = False
) -> tuple[str | None, dict, str | None]:
    """`span`, then the fallback: a request that names no period is asking for
    the newest board worth showing, so a default period nobody has played in
    steps back to the most recent one with plays. A `date=` or `month=` is a
    pin -- tripbot's !lastmonth reads a month by name and must get that month,
    empty or not -- so a pinned request is span's answer as is.

    One query either way: the newest played date at or before the default
    period is the default period itself whenever that has plays."""
    period, cache, error = span(board, params, now, open_ok)
    if error or params.get("date") is not None or params.get("month") is not None:
        return period, cache, error
    # "-31" sorts after every day of the month, and a date in the next month
    # (open from 10:00 UTC the day before) sorts after it.
    row = await db.fetchone(
        LATEST_PLAYED, period if board == "daily" else period + "-31"
    )
    if row and row["date"]:
        period = row["date"] if board == "daily" else row["date"][:7]
    return period, cache, None


def label(names: list[str]) -> list[str]:
    """Number the players who turn up wearing the same name, in board order, every
    member of a colliding set included -- a lone "(2)" reads as a dropped row. A
    clash belongs to a rendered board, not a play, so it is never stored."""
    totals: dict[str, int] = {}
    for name in names:
        totals[name] = totals.get(name, 0) + 1
    seen: dict[str, int] = {}
    out = []
    for name in names:
        if totals[name] == 1:
            out.append(name)
            continue
        seen[name] = seen.get(name, 0) + 1
        out.append(f"{name} ({seen[name]})")
    return out


async def standings(db, board: str, period: str) -> tuple[list[dict], list[str]]:
    """One served board's rows (player_id, points, name) and the label each one
    renders under. Shared with the admin marks read, so the owner's labels line
    up with the public rows they decorate."""
    results = await db.fetchall(DAILY if board == "daily" else MONTHLY, period, ROWS)
    # The placeholder goes on before the numbering, so nameless players are
    # numbered against each other rather than left as identical rows.
    return results, label([r["name"] or PLACEHOLDER for r in results])


async def best_rows(db, now=None) -> list[dict]:
    """The best-days rows (player_id, date, points, name), best first. A kept row
    whose player has since been merged away is read again."""
    read = (BEST, rules.last_closed_date(now), ROWS)
    days = await cached(db, BEST_TTL, now, *read)
    names = await names_of(db, days)
    if any(r["player_id"] not in names for r in days):
        BOARD_CACHE.pop(read, None)
        days = await cached(db, BEST_TTL, now, *read)
        names = await names_of(db, days)
    return [{**r, "name": names.get(r["player_id"])} for r in days]


async def names_of(db, rows: list[dict]) -> dict[str, str | None]:
    ids = json.dumps(sorted({r["player_id"] for r in rows}))
    return {r["player_id"]: r["name"] for r in await db.fetchall(NAMES, ids)}


async def best_standings(db, now=None) -> tuple[list[dict], list[str]]:
    """The best-days rows and the label each one shows, in board order. Players
    are numbered apart by id, not by row, since one player can fill several
    rows."""
    results = await best_rows(db, now)
    ids = list(dict.fromkeys(r["player_id"] for r in results))
    first = {r["player_id"]: r["name"] for r in reversed(results)}
    names = dict(zip(ids, label([first[i] or PLACEHOLDER for i in ids]), strict=True))
    return results, [names[r["player_id"]] for r in results]


async def best(db, now=None) -> tuple[int, dict, dict]:
    """The best-days board: `rows` as on the other boards, plus `dates`, parallel
    to it, naming the day each total was played."""
    results, names = await best_standings(db, now)
    return (
        200,
        {
            "board": "best",
            "period": "all",
            "rows": [[n, r["points"]] for n, r in zip(names, results, strict=True)],
            "dates": [r["date"] for r in results],
        },
        CACHE,
    )


async def leaderboard(db, params, now=None) -> tuple[int, dict, dict]:
    board = params.get("board") or "daily"
    if board == "best":
        if params.get("date") is not None or params.get("month") is not None:
            return 400, {"error": "the best board takes no date or month"}, CACHE
        return await best(db, now)
    if board not in ("daily", "monthly"):
        return 400, {"error": "board must be daily, monthly or best"}, CACHE

    period, cache, error = await served(db, board, params, now)
    if error:
        return 400, {"error": error}, CACHE

    results, names = await standings(db, board, period)
    rows = [[n, r["points"]] for n, r in zip(names, results, strict=True)]
    body = {"board": board, "period": period, "rows": rows}
    prev = await previous(db, board, period, now)
    if prev:
        body["prev"] = [prev.get(r["player_id"], 0) for r in results]
    return 200, body, cache


async def previous(db, board: str, period: str, now=None) -> dict[str, int]:
    """Each player's 1-based position on the board this one is compared against,
    by player_id: the day before for a daily board; for the running month, the
    same month counting only plays before the last closed date. A finished month
    never moves, so it has none; empty means there is nothing to compare."""
    if board == "daily":
        day = (dt.date.fromisoformat(period) - dt.timedelta(days=1)).isoformat()
        read = (PREV_DAILY, day, PREV_ROWS)
    elif period == rules.month_of(now):
        cutoff = rules.last_closed_date(now)
        read = (PREV_MONTHLY, period, cutoff, PREV_ROWS)
    else:
        return {}
    results = await cached(db, PREV_TTL, now, *read)
    return {r["player_id"]: i for i, r in enumerate(results, 1)}
