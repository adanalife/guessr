#!/usr/bin/env python3
"""Cover the Python /api/progress against the real migrations: a player's rounds
on a date come back in dealt order with the score on record, and nobody
else's do. Also the streak of finished days a daily score carries.
"""

import asyncio

from server.db import Sqlite
from server.progress import progress
from server.score import streak

DATE, PHONE, DESKTOP = "2026-08-02", "phone-id", "desktop-id"


async def seeded() -> Sqlite:
    db = Sqlite().migrate()
    for i in (1, 2, 3):
        await db.execute(
            "INSERT INTO rounds (image, median_km, mean_cos, batch, slug, source_ts_sec, clip_ts_sec, radius_m)"
            " VALUES (?, 10, 0.07, 'test', 'slug', 20, 20, 60)",
            f"{i}.mp4",
        )
        await db.execute(
            "INSERT INTO round_days (date, position, image) VALUES (?, ?, ?)",
            DATE,
            i,
            f"{i}.mp4",
        )
        await db.execute(
            "INSERT INTO answers (image, lat, lng, state, filmed) VALUES (?, 34, -118, 'CA', '2018-03-20')",
            f"{i}.mp4",
        )
    # Dealt 1, 2, 3; inserted out of order so the ORDER BY is what sorts them.
    for player, img, points, guess in (
        (PHONE, "2.mp4", 200, (41, -100)),
        (PHONE, "1.mp4", 100, (40, -100)),
        (DESKTOP, "1.mp4", 5000, (34, -118)),
    ):
        await db.execute(
            "INSERT INTO plays (date, player_id, image, km, points, guess_lat, guess_lng)"
            " VALUES (?, ?, ?, 1.5, ?, ?, ?)",
            DATE,
            player,
            img,
            points,
            *guess,
        )
    return db


async def test_progress() -> None:
    db = await seeded()
    for bad in (
        None,
        {},
        {"date": DATE},
        {"player_id": PHONE},
        {"date": "2026-13-01", "player_id": PHONE},
    ):
        assert (await progress(db, bad))[0] == 400, bad

    status, body = await progress(db, {"date": DATE, "player_id": PHONE})
    assert status == 200 and body["date"] == DATE
    assert [r["image"] for r in body["rounds"]] == ["1.mp4", "2.mp4"], body
    first = body["rounds"][0]
    assert first == {
        "image": "1.mp4",
        "km": 1.5,
        "points": 100,
        "guess_lat": 40,
        "guess_lng": -100,
        "lat": 34,
        "lng": -118,
        "state": "CA",
        "filmed": "2018-03-20",
    }, first

    # A play whose round was swapped out of the day keeps its row, after the
    # dealt ones, though it was played first.
    await db.execute(
        "INSERT INTO answers (image, lat, lng, state, filmed) VALUES ('9.mp4', 34, -118, 'CA', '2018-03-20')"
    )
    await db.execute(
        "INSERT INTO plays (date, player_id, image, km, points, played_at)"
        " VALUES (?, ?, '9.mp4', 1, 1, '2026-08-01 00:00:00')",
        DATE,
        PHONE,
    )
    _, swapped = await progress(db, {"date": DATE, "player_id": PHONE})
    assert [r["image"] for r in swapped["rounds"]] == ["1.mp4", "2.mp4", "9.mp4"], (
        swapped
    )

    _, other = await progress(db, {"date": "2026-08-03", "player_id": PHONE})
    assert other["rounds"] == [], "a date the player never played has rounds"
    _, nobody = await progress(db, {"date": DATE, "player_id": "stranger"})
    assert nobody["rounds"] == [], "a stranger sees plays"

    # A replayed date has no round_days, so played_at is the only order. Inserted
    # in neither image nor played order, so neither the key nor rowid sorts them.
    replay = "2026-07-01"
    for img, at in (
        ("2.mp4", "2026-07-01 10:00:02"),
        ("3.mp4", "2026-07-01 10:00:00"),
        ("1.mp4", "2026-07-01 10:00:01"),
    ):
        await db.execute(
            "INSERT INTO plays (date, player_id, image, km, points, played_at)"
            " VALUES (?, ?, ?, 1, 1, ?)",
            replay,
            PHONE,
            img,
            at,
        )
    _, replayed = await progress(db, {"date": replay, "player_id": PHONE})
    assert [r["image"] for r in replayed["rounds"]] == ["3.mp4", "1.mp4", "2.mp4"], (
        replayed
    )


async def test_streak() -> None:
    db = Sqlite().migrate()
    images = [f"s{i}.mp4" for i in range(5)]
    for image in images:
        await db.execute(
            "INSERT INTO answers (image, lat, lng, state, filmed) VALUES (?, 34, -118, 'CA', '2018-03-20')",
            image,
        )

    async def play(player, date, rounds=5):
        for image in images[:rounds]:
            await db.execute(
                "INSERT INTO plays (date, player_id, image, km, points) VALUES (?, ?, ?, 1, 1)",
                date,
                player,
                image,
            )

    cases = {
        "none": ([], (0, None)),
        "one": ([("2026-08-02", 5)], (1, "2026-08-02")),
        "run": (
            [("2026-08-01", 5), ("2026-08-02", 5), ("2026-08-03", 5)],
            (3, "2026-08-03"),
        ),
        # Only the run ending at the latest finished day counts.
        "gap": (
            [
                ("2026-07-28", 5),
                ("2026-07-29", 5),
                ("2026-08-01", 5),
                ("2026-08-02", 5),
            ],
            (2, "2026-08-02"),
        ),
        # Four plays is not a finished day: it neither extends nor ends a run.
        "unfinished": (
            [("2026-08-01", 5), ("2026-08-02", 5), ("2026-08-03", 4)],
            (2, "2026-08-02"),
        ),
        "broken": (
            [("2026-08-01", 5), ("2026-08-02", 4), ("2026-08-03", 5)],
            (1, "2026-08-03"),
        ),
        "months": (
            [
                ("2026-02-27", 5),
                ("2026-02-28", 5),
                ("2026-03-01", 5),
                ("2026-03-02", 5),
            ],
            (4, "2026-03-02"),
        ),
        "years": ([("2026-12-31", 5), ("2027-01-01", 5)], (2, "2027-01-01")),
    }
    for player, (days, _) in cases.items():
        for date, rounds in days:
            await play(player, date, rounds)
    for player, (_, want) in cases.items():
        got = await streak(db, player)
        assert (got["streak"], got["streak_date"]) == want, (player, got)


asyncio.run(test_progress())
asyncio.run(test_streak())
print(
    "ok: /api/progress answers a player's own rounds in dealt order, and streaks count"
)
