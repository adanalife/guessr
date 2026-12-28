#!/usr/bin/env python3
"""Cover the edges of /api/leaderboard a board with one tidy month of distinct
scores never reaches: the last days of a month, players level on points, and
the minute a date closes. Each is invisible on a typical day and wrong on the
one day it matters.
"""

import asyncio
import datetime as dt

from server.db import Sqlite
from server.leaderboard import BOARD_CACHE, leaderboard


def db(rows) -> Sqlite:
    """rows: (date, player, points, handle), one play each on its own image."""
    BOARD_CACHE.clear()
    d = Sqlite().migrate()
    for i, (date, player, points, handle) in enumerate(rows):
        d.conn.execute(
            "INSERT INTO answers (image, lat, lng, state, filmed) "
            "VALUES (?, 34.0, -118.0, 'CA', '2018-03-20')",
            (f"{i}.jpg",),
        )
        d.conn.execute(
            "INSERT INTO plays (date, player_id, image, km, points, handle) "
            "VALUES (?, ?, ?, 1.0, ?, ?)",
            (date, player, f"{i}.jpg", points, handle),
        )
    return d


def at(s: str) -> dt.datetime:
    return dt.datetime.fromisoformat(s).replace(tzinfo=dt.UTC)


async def test_month_end() -> None:
    """A play on the 31st is in its month, and a month whose only plays fall on
    its last days is still the newest board with anyone on it."""
    d = db(
        [
            ("2026-07-15", "p1", 100, "Amber Basin"),
            ("2026-08-30", "p2", 200, "Winding Valley"),
            ("2026-08-31", "p2", 300, "Winding Valley"),
        ]
    )
    now = at("2026-08-31T18:00:00")
    for q in ({"board": "monthly"}, {"board": "monthly", "month": "2026-08"}):
        _, body, _ = await leaderboard(d, q, now)
        assert (body["period"], body["rows"]) == (
            "2026-08",
            [["Winding Valley", 500]],
        ), (q, body)


async def test_ties() -> None:
    """Players level on points place in player_id order on every board, however
    the plays were inserted: /api/guesses resolves a rank by re-running the board,
    so an order that could go either way would open the wrong player's guesses."""
    day = "2026-08-19"
    d = db(
        [
            (day, "p3", 100, "Lucky Overpass"),
            (day, "p1", 100, "Amber Basin"),
            (day, "p2", 100, "Winding Valley"),
        ]
    )
    now = at("2026-08-20T12:00:00")
    want = [["Amber Basin", 100], ["Winding Valley", 100], ["Lucky Overpass", 100]]
    for board in ("daily", "monthly"):
        assert (await leaderboard(d, {"board": board}, now))[1]["rows"] == want, board

    # The best-days board breaks a tie by the earlier date, then by player.
    d = db(
        [
            ("2026-08-19", "p1", 100, "Amber Basin"),
            ("2026-08-18", "p2", 100, "Winding Valley"),
            ("2026-08-18", "p1", 100, "Amber Basin"),
            ("2026-08-17", "p3", 100, "Lucky Overpass"),
        ]
    )
    body = (await leaderboard(d, {"board": "best"}, now))[1]
    assert (body["rows"], body["dates"]) == (
        [
            ["Lucky Overpass", 100],
            ["Amber Basin", 100],
            ["Winding Valley", 100],
            ["Amber Basin", 100],
        ],
        ["2026-08-17", "2026-08-18", "2026-08-18", "2026-08-19"],
    ), body


async def test_best_nameless() -> None:
    """Two nameless players on the best-days board are numbered apart, each
    keeping one number across their own rows."""
    d = db(
        [
            ("2026-08-17", "p1", 300, None),
            ("2026-08-18", "p2", 200, None),
            ("2026-08-19", "p1", 100, None),
        ]
    )
    body = (await leaderboard(d, {"board": "best"}, at("2026-08-20T12:00:00")))[1]
    assert body["rows"] == [
        ["anonymous (1)", 300],
        ["anonymous (2)", 200],
        ["anonymous (1)", 100],
    ], body


async def test_close() -> None:
    """A date's board opens the second its play window shuts, 12:00 UTC the day
    after, and not before: until then its standings can still reorder."""
    d = db(
        [
            ("2026-08-18", "p1", 100, "Amber Basin"),
            ("2026-08-19", "p2", 200, "Winding Valley"),
        ]
    )
    pinned = {"board": "daily", "date": "2026-08-19"}

    before = at("2026-08-20T11:59:59")
    assert (await leaderboard(d, pinned, before))[:2] == (
        400,
        {"error": "date has not closed yet"},
    )
    assert (await leaderboard(d, {}, before))[1]["period"] == "2026-08-18"

    closed = at("2026-08-20T12:00:00")
    assert (await leaderboard(d, pinned, closed))[1]["rows"] == [
        ["Winding Valley", 200]
    ]
    assert (await leaderboard(d, {}, closed))[1]["period"] == "2026-08-19"


asyncio.run(test_month_end())
asyncio.run(test_ties())
asyncio.run(test_best_nameless())
asyncio.run(test_close())
print("ok: the boards hold at a month's end, on a tie and at the minute a date closes")
