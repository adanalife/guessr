#!/usr/bin/env python3
"""Cover /api/event against the real migrations: a known kind is counted once
per request under today's date, and nothing else is written at all.
"""

import asyncio

from server.db import Sqlite
from server.event import KINDS, event


async def main() -> None:
    db = Sqlite().migrate()

    def table():
        return db.conn.execute(
            "SELECT kind, day = date('now'), n FROM page_events ORDER BY kind"
        ).fetchall()

    for bad in (None, [], {}, {"kind": None}, {"kind": 7}, {"kind": "About"},
                {"kind": "drop table"}, {"kind": ["about"]}):  # fmt: skip
        status, body = await event(db, bad)
        assert status == 400 and "error" in body, f"{bad!r} accepted"
    assert table() == [], "a refused event was counted"

    for kind in ("about", "about", "twitch"):
        assert await event(db, {"kind": kind}) == (204, None)
    assert [tuple(r) for r in table()] == [("about", 1, 2), ("twitch", 1, 1)]

    # An earlier day's count is its own row, left alone.
    db.conn.execute("INSERT INTO page_events VALUES ('about', '2026-01-01', 9)")
    await event(db, {"kind": "about"})
    by_day = db.conn.execute(
        "SELECT n FROM page_events WHERE kind = 'about' ORDER BY day"
    ).fetchall()
    assert [r[0] for r in by_day] == [9, 3]
    assert {"about", "twitch", "youtube"} == KINDS


asyncio.run(main())
print("ok: /api/event counts a known kind per day and refuses the rest")
