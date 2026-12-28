#!/usr/bin/env python3
"""Cover the Python /api/leaderboard against the real migrations: who places, in
what order, under which name, and which span each board serves. The same cases
test_leaderboard.mjs holds the JavaScript to, on a fixed clock instead of the
wall one.
"""

import asyncio
import datetime as dt

from server import rules
from server.db import Sqlite
from server.leaderboard import (
    BEST,
    BEST_TTL,
    BOARD_CACHE,
    CACHE,
    DAILY,
    MONTHLY,
    PREV_DAILY,
    PREV_MONTHLY,
    PREV_TTL,
    label,
    leaderboard,
    span,
)

NOW = dt.datetime(2026, 8, 20, 12, tzinfo=dt.UTC)
DAY = "2026-08-19"  # the last closed date at NOW
MONTH = "2026-08"


def db(rows) -> Sqlite:
    """rows: (date, player, image, points, handle[, played_at]). played_at is a
    plain string, so a test can hand-place rows in time. A new database starts
    with no cached boards, so every test reads its own."""
    BOARD_CACHE.clear()
    d = Sqlite().migrate()
    for image in {r[2] for r in rows} | {"a.jpg"}:
        d.conn.execute(
            "INSERT INTO answers (image, lat, lng, state, filmed) "
            "VALUES (?, 34.0, -118.0, 'CA', '2018-03-20')",
            (image,),
        )
    for tick, (date, player, image, points, handle, *when) in enumerate(rows):
        d.conn.execute(
            "INSERT INTO plays (date, player_id, image, km, points, handle, played_at) "
            "VALUES (?, ?, ?, 1.0, ?, ?, ?)",
            (
                date,
                player,
                image,
                points,
                handle,
                *(when or [f"2026-08-01 12:00:{tick:02}"]),
            ),
        )
    return d


def board(d: Sqlite, sql: str, period: str) -> list:
    return [[r["name"], r["points"]] for r in d.conn.execute(sql, (period, 10))]


def test_names() -> None:
    # A reroll mid-day wins in both directions, so this is not pinning a sort.
    for first, second in [
        ("Winding Valley", "Amber Basin"),
        ("Amber Basin", "Winding Valley"),
    ]:
        d = db(
            [
                ("2026-08-01", "p1", "a.jpg", 100, first),
                ("2026-08-01", "p1", "b.jpg", 200, second),
            ]
        )
        assert board(d, DAILY, "2026-08-01") == [[second, 300]], f"{first} -> {second}"

    # The rename reaches back to a day that closed before it existed.
    d = db(
        [
            ("2026-07-30", "p1", "a.jpg", 100, "Amber Basin"),
            ("2026-08-01", "p1", "b.jpg", 100, "Winding Valley"),
        ]
    )
    assert board(d, DAILY, "2026-07-30") == [["Winding Valley", 100]]

    # A nameless play does not blank a name; no name anywhere still places.
    d = db(
        [
            ("2026-08-01", "p1", "a.jpg", 100, "Amber Basin"),
            ("2026-08-01", "p1", "b.jpg", 100, None),
        ]
    )
    assert board(d, DAILY, "2026-08-01") == [["Amber Basin", 200]]
    assert board(
        db([("2026-08-01", "p1", "a.jpg", 100, None)]), DAILY, "2026-08-01"
    ) == [[None, 100]]

    # An operator alias outranks the drawn name back through history; clearing it
    # hands the player back their own; the note is never served.
    d = db(
        [
            ("2026-08-01", "p1", "a.jpg", 100, "Amber Basin"),
            ("2026-08-02", "p1", "b.jpg", 200, "Winding Valley"),
            ("2026-08-02", "p2", "c.jpg", 50, "Dusty Lookout"),
        ]
    )
    d.conn.execute(
        "INSERT INTO players (player_id, alias, note) VALUES ('p1', 'Phil', 'secret')"
    )
    assert board(d, DAILY, "2026-08-01") == [["Phil", 100]]
    assert board(d, DAILY, "2026-08-02") == [["Phil", 200], ["Dusty Lookout", 50]]
    d.conn.execute("UPDATE players SET alias = NULL WHERE player_id = 'p1'")
    assert board(d, DAILY, "2026-08-02") == [
        ["Winding Valley", 200],
        ["Dusty Lookout", 50],
    ]
    assert "secret" not in str(board(d, DAILY, "2026-08-02"))

    # Same second, two rounds: insert order decides.
    when = "2026-08-01 12:00:00"
    d = db(
        [
            ("2026-08-01", "p1", "a.jpg", 100, "Amber Basin", when),
            ("2026-08-01", "p1", "b.jpg", 100, "Winding Valley", when),
        ]
    )
    assert board(d, DAILY, "2026-08-01") == [["Winding Valley", 200]]


def test_ranking() -> None:
    d = db(
        [
            ("2026-08-01", "p1", "a.jpg", 100, "Amber Basin"),
            ("2026-08-01", "p2", "a.jpg", 400, "Amber Basin"),
            ("2026-08-01", "p1", "b.jpg", 200, "Amber Basin"),
            ("2026-08-02", "p1", "a.jpg", 900, "Amber Basin"),
            ("2026-07-31", "p1", "a.jpg", 500, "Amber Basin"),
        ]
    )
    assert board(d, DAILY, "2026-08-01") == [["Amber Basin", 400], ["Amber Basin", 300]]
    assert board(d, MONTHLY, "2026-08") == [["Amber Basin", 1200], ["Amber Basin", 400]]

    # Several players over several dates, so the planner has a reason to seek:
    # a scan here is invisible in the rows and shows up only as D1 rows-read.
    d = db(
        [
            (date, p, f"{p}-{date}.jpg", 100, f"Name {p}")
            for date in ("2026-08-01", "2026-08-02", "2026-08-03")
            for p in ("p1", "p2", "p3", "p4")
        ]
    )
    for sql, period in ((DAILY, "2026-08-01"), (MONTHLY, "2026-08")):
        plan = "\n".join(
            r["detail"]
            for r in d.conn.execute(f"EXPLAIN QUERY PLAN {sql}", (period, 10))
        )
        assert "INDEX plays_by_player_recent" in plan, plan
        # The span seeks on the date rather than reading every play.
        assert "SCAN p" not in plan, plan
    for sql, args in (
        (PREV_DAILY, ("2026-08-01", 1000)),
        (PREV_MONTHLY, ("2026-08", "2026-08-03", 1000)),
    ):
        plan = "\n".join(
            r["detail"] for r in d.conn.execute(f"EXPLAIN QUERY PLAN {sql}", args)
        )
        assert "SCAN p" not in plan, plan


def test_label() -> None:
    assert label(["Amber Basin", "Winding Valley", "Amber Basin"]) == [
        "Amber Basin (1)",
        "Winding Valley",
        "Amber Basin (2)",
    ]
    distinct = ["Amber Basin", "Winding Valley", "Lucky Overpass"]
    assert (
        label(distinct) == distinct
        and label([]) == []
        and label(["Amber Basin"]) == ["Amber Basin"]
    )
    assert label(["A B"] * 3) == ["A B (1)", "A B (2)", "A B (3)"]
    assert label(["A", "B", "A", "B"]) == ["A (1)", "B (1)", "A (2)", "B (2)"]
    assert label(["anonymous", "Amber Basin", "anonymous"]) == [
        "anonymous (1)",
        "Amber Basin",
        "anonymous (2)",
    ]
    longest = f"{max(rules.ADJECTIVES, key=len)} {max(rules.NOUNS, key=len)}"
    assert all(len(n) <= 25 for n in label([longest] * 10)), "too wide for a board row"


async def test_handler() -> None:
    d = db(
        [
            (DAY, "p1", "a.jpg", 100, "Amber Basin"),
            (DAY, "p2", "a.jpg", 400, "Winding Valley"),
            ("2026-08-15", "p3", "a.jpg", 900, "Lucky Overpass"),
            ("2020-01-01", "p4", "a.jpg", 4000, "Distant Shore"),
        ]
    )

    async def get(**q):
        return await leaderboard(d, q, NOW)

    daily_rows = [["Winding Valley", 400], ["Amber Basin", 100]]
    monthly_rows = [["Lucky Overpass", 900], *daily_rows]
    for q in ({"board": "daily"}, {}, {"other": "1"}):
        assert await get(**q) == (
            200,
            {"board": "daily", "period": DAY, "rows": daily_rows},
            {"cache-control": "public, max-age=60"},
        ), q
    # Only Lucky Overpass played before the last closed date, so the other two
    # are new since the month's previous board.
    assert (await get(board="monthly"))[:2] == (
        200,
        {"board": "monthly", "period": MONTH, "rows": monthly_rows, "prev": [1, 0, 0]},
    )
    for b in ("weekly", "Daily", "MONTHLY", "all", "daily' OR 1=1"):
        assert (await get(board=b))[:2] == (
            400,
            {"error": "board must be daily, monthly or best"},
        ), b

    status, body, headers = await get(board="daily", date="2020-01-01")
    assert (status, body["rows"]) == (200, [["Distant Shore", 4000]])
    assert headers["cache-control"] == "public, max-age=3600"
    assert (await get(board="daily", date="2019-06-15"))[1]["rows"] == []

    for q, error in [
        ({"board": "daily", "date": "2026-08-20"}, "date has not closed yet"),
        ({"board": "daily", "date": "2026-08-21"}, "date has not closed yet"),
        *(
            ({"board": "daily", "date": x}, "date must be YYYY-MM-DD")
            for x in (
                "2026-8-1",
                "2026-08",
                "yesterday",
                "2026-02-31",
                "",
                "0001-01-01",
            )
        ),
        (
            {"board": "monthly", "date": "2020-01-01"},
            "date applies to the daily board only",
        ),
        (
            {"board": "daily", "month": "2020-01"},
            "month applies to the monthly board only",
        ),
        ({"board": "monthly", "month": "2026-09"}, "month has not started yet"),
        *(
            ({"board": "monthly", "month": m}, "month must be YYYY-MM")
            for m in ("2026-8", "2026-13", "2026-00", "2026-08-01", "august", "")
        ),
    ]:
        assert (await get(**q))[:2] == (400, {"error": error}), q

    status, body, headers = await get(board="monthly", month="2020-01")
    assert (
        body["rows"] == [["Distant Shore", 4000]]
        and headers["cache-control"] == "public, max-age=3600"
    )
    assert (await get(board="monthly", month="2019-06"))[1]["rows"] == []
    status, body, headers = await get(board="monthly", month=MONTH)
    assert "prev" not in (await get(board="monthly", month="2020-01"))[1]
    assert (
        body["rows"] == monthly_rows
        and headers["cache-control"] == "public, max-age=60"
    )

    # The placeholder goes on before numbering, so nameless players number apart.
    nameless = db(
        [
            (DAY, "p1", "a.jpg", 300, None),
            (DAY, "p2", "a.jpg", 200, "Amber Basin"),
            (DAY, "p3", "a.jpg", 100, None),
        ]
    )
    assert (await leaderboard(nameless, {}, NOW))[1]["rows"] == [
        ["anonymous (1)", 300],
        ["Amber Basin", 200],
        ["anonymous (2)", 100],
    ]

    # Up to two days a month the last closed date is the month before. Nobody
    # has played the new month, so the unnamed monthly board is still August's,
    # labeled as such; the month named outright is served empty.
    early = dt.datetime(2026, 9, 1, 12, tzinfo=dt.UTC)
    status, body, _ = await leaderboard(d, {"board": "monthly"}, early)
    assert (body["period"], body["rows"]) == (MONTH, monthly_rows)
    status, body, _ = await leaderboard(
        d, {"board": "monthly", "month": "2026-09"}, early
    )
    assert (body["period"], body["rows"]) == ("2026-09", [])

    # The daily board steps back the same way: the last closed date has no
    # plays, so the newest date with any is served -- and a date named outright
    # stays that date. A date in a later month stays out of a month's fallback.
    quiet = db(
        [
            ("2026-08-15", "p3", "a.jpg", 900, "Lucky Overpass"),
            ("2026-09-01", "p5", "a.jpg", 50, "Far Future"),
        ]
    )
    status, body, headers = await leaderboard(quiet, {}, NOW)
    assert (body["period"], body["rows"]) == ("2026-08-15", [["Lucky Overpass", 900]])
    assert headers["cache-control"] == "public, max-age=60"
    status, body, _ = await leaderboard(quiet, {"board": "daily", "date": DAY}, NOW)
    assert (body["period"], body["rows"]) == (DAY, [])
    status, body, _ = await leaderboard(quiet, {"board": "monthly"}, NOW)
    assert (body["period"], body["rows"]) == (MONTH, [["Lucky Overpass", 900]])
    status, body, _ = await leaderboard(quiet, {"board": "monthly"}, early)
    assert body["period"] == "2026-09"
    # Nothing played anywhere: the default period, empty, rather than an error.
    status, body, _ = await leaderboard(db([]), {}, NOW)
    assert (status, body["period"], body["rows"]) == (200, DAY, [])


async def test_prev() -> None:
    """`prev` is each row's position on the board before: 0 for a player who
    was not on it, the key absent when there is no such board."""
    yesterday = "2026-08-18"
    # Twelve players yesterday, p12 last; today p12 climbs to ninth. Past the
    # ten served rows, so the previous board must be read deeper than ROWS.
    plays = [(yesterday, f"p{i:02}", "a.jpg", 1000 - i, f"P {i}") for i in range(1, 13)]
    plays += [(DAY, f"p{i:02}", "a.jpg", 1000 - i, f"P {i}") for i in range(1, 9)]
    plays += [
        (DAY, "p11", "a.jpg", 1, "P 11"),
        (DAY, "p12", "a.jpg", 500, "P 12"),
        (DAY, "new", "a.jpg", 600, "Newcomer"),
    ]
    d = db(plays)

    async def get(**q):
        return (await leaderboard(d, q, NOW))[1]

    body = await get(board="daily")
    names = [n for n, _ in body["rows"]]
    assert len(names) == 10, names
    assert names[8:] == ["Newcomer", "P 12"], names
    # p01..p08 kept 1..8; Newcomer is new; p12 moved 12th -> 10th.
    assert body["prev"] == [1, 2, 3, 4, 5, 6, 7, 8, 0, 12], body
    # Matched by id, not name: an alias changes nothing.
    d.conn.execute("INSERT INTO players (player_id, alias) VALUES ('p12', 'Alias')")
    assert (await get(board="daily"))["prev"] == body["prev"]

    # A day whose previous day nobody played carries no prev.
    assert "prev" not in await get(board="daily", date=yesterday)

    # The running month's previous board stops before the last closed date:
    # plays on DAY (and any still-open date) are left out of it.
    month = await get(board="monthly")
    # Month totals: p01..p08 twice, then p12 (988 + 500) ahead of p09; the
    # previous board is yesterday's alone, where p12 was twelfth.
    assert (month["period"], month["prev"]) == (
        MONTH,
        [1, 2, 3, 4, 5, 6, 7, 8, 12, 9],
    ), month

    # A finished month never moves, so it has no prev; neither does a running
    # month whose only plays are on or after the last closed date.
    early = dt.datetime(2026, 9, 2, 12, tzinfo=dt.UTC)  # last closed 2026-08-31
    assert (
        "prev"
        not in (await leaderboard(d, {"board": "monthly", "month": MONTH}, early))[1]
    )
    fresh = db([("2026-08-19", "p1", "a.jpg", 100, "Amber Basin")])
    assert "prev" not in (await leaderboard(fresh, {"board": "monthly"}, NOW))[1]


async def test_prev_cache() -> None:
    """A previous board is read once per window and reread after it, while the
    served board is read on every request."""
    d = db(
        [
            ("2026-08-15", "p1", "a.jpg", 900, "Lucky Overpass"),
            (DAY, "p2", "a.jpg", 400, "Winding Valley"),
        ]
    )
    reads = []
    fetchall = d.fetchall

    async def counted(sql, *args):
        reads.append(sql)
        return await fetchall(sql, *args)

    d.fetchall = counted

    async def get(now):
        reads.clear()
        body = (await leaderboard(d, {"board": "monthly"}, now))[1]
        return body["prev"], reads.count(MONTHLY), reads.count(PREV_MONTHLY)

    assert await get(NOW) == ([1, 0], 1, 1)
    within = NOW + PREV_TTL - dt.timedelta(seconds=1)
    assert await get(within) == ([1, 0], 1, 0)
    # A link merge folds p1 into p2 inside the window: served late, then reread.
    # p2 now leads with p1's plays, and the cached board has only p1 on it.
    d.conn.execute("UPDATE plays SET player_id = 'p2' WHERE player_id = 'p1'")
    assert await get(within) == ([0], 1, 0)
    assert await get(NOW + PREV_TTL) == ([1], 1, 1)
    # A board nobody asks for again does not stay: past its minute, the next
    # read of any board that misses the cache drops it.
    await leaderboard(d, {"board": "daily"}, NOW + 2 * PREV_TTL)
    assert [key[0] for key in BOARD_CACHE] == [PREV_DAILY], list(BOARD_CACHE)


async def test_best() -> None:
    d = db(
        [
            (DAY, "p1", "a.jpg", 100, "Amber Basin"),
            (DAY, "p1", "b.jpg", 300, "Amber Basin"),
            ("2026-08-15", "p1", "a.jpg", 500, "Amber Basin"),
            ("2026-08-15", "p2", "a.jpg", 250, "Amber Basin"),
            ("2026-08-14", "p3", "a.jpg", 50, None),
            # Today is still open, so its total does not place yet.
            ("2026-08-20", "p2", "a.jpg", 9000, "Amber Basin"),
        ]
    )
    status, body, _ = await leaderboard(d, {"board": "best"}, NOW)
    assert status == 200
    # Same player twice keeps one name; a different player wearing it is numbered.
    assert body == {
        "board": "best",
        "period": "all",
        "rows": [
            ["Amber Basin (1)", 500],
            ["Amber Basin (1)", 400],
            ["Amber Basin (2)", 250],
            ["anonymous", 50],
        ],
        "dates": ["2026-08-15", DAY, "2026-08-15", "2026-08-14"],
    }, body
    for q in ({"date": DAY}, {"month": MONTH}):
        assert (await leaderboard(d, {"board": "best", **q}, NOW))[0] == 400, q


async def test_best_cached() -> None:
    """Ranking every closed day is read once an hour; a name is read each time."""
    d = db([(DAY, "p1", "a.jpg", 100, "Amber Basin")])
    reads = []
    fetchall = d.fetchall

    async def counted(sql, *args):
        reads.append(sql)
        return await fetchall(sql, *args)

    d.fetchall = counted

    async def get(now):
        body = (await leaderboard(d, {"board": "best"}, now))[1]
        return body["rows"], reads.count(BEST)

    assert await get(NOW) == ([["Amber Basin", 100]], 1)
    d.conn.execute("INSERT INTO players (player_id, alias) VALUES ('p1', 'Copper')")
    within = NOW + BEST_TTL - dt.timedelta(seconds=1)
    assert await get(within) == ([["Copper", 100]], 1)
    assert await get(NOW + BEST_TTL) == ([["Copper", 100]], 2)
    # A link merge folding the player away is seen inside the hour.
    d.conn.execute("UPDATE plays SET player_id = 'p2'")
    later = NOW + BEST_TTL + dt.timedelta(seconds=1)
    assert await get(later) == ([["Amber Basin", 100]], 3)
    # A date closing is a new board, inside the hour or not.
    assert await get(NOW + dt.timedelta(days=1)) == ([["Amber Basin", 100]], 4)


async def test_smoke_player() -> None:
    # The smoke run's pin (exactly 40, -100) keeps it off every board, and a
    # day only it played is not the newest board worth showing.
    d = db(
        [
            ("2026-08-18", "p1", "a.jpg", 100, "Amber Basin"),
            (DAY, "smoke", "a.jpg", 5000, "Midnight Lookout"),
            ("2026-08-18", "smoke", "b.jpg", 5000, "Midnight Lookout"),
        ]
    )
    d.conn.execute(
        "UPDATE plays SET guess_lat = 40, guess_lng = -100 WHERE player_id = 'smoke'"
    )
    # A real guess near the pin, and one stored before guesses were (NULL),
    # both still count.
    d.conn.execute(
        "UPDATE plays SET guess_lat = 40, guess_lng = -100.5 WHERE player_id = 'p1'"
    )
    for q in ({"board": "daily"}, {"board": "monthly"}, {"board": "best"}):
        status, body, _ = await leaderboard(d, q, NOW)
        assert status == 200 and body["rows"] == [["Amber Basin", 100]], (q, body)
    assert (await leaderboard(d, {"board": "daily"}, NOW))[1]["period"] == "2026-08-18"
    d.conn.execute(
        "UPDATE plays SET guess_lat = NULL, guess_lng = NULL WHERE player_id = 'p1'"
    )
    assert board(d, DAILY, "2026-08-18") == [["Amber Basin", 100]]


def test_open_ok_cache() -> None:
    # The owner's read of a date still open is a minute's cache, not a closed
    # date's hour: its standings still move.
    assert span("daily", {"date": "2026-08-20"}, NOW, open_ok=True) == (
        "2026-08-20",
        CACHE,
        None,
    )


test_names()
test_ranking()
test_label()
test_open_ok_cache()
asyncio.run(test_handler())
asyncio.run(test_prev())
asyncio.run(test_prev_cache())
asyncio.run(test_best())
asyncio.run(test_best_cached())
asyncio.run(test_smoke_player())
print("ok: the Python /api/leaderboard matches the contract test_leaderboard.mjs holds")
