#!/usr/bin/env python3
"""Cover the Python /api/link against the real migrations. A merge rewrites a
player's history, so these are about what it must never do: leave a round
counted twice, overwrite a score on record, or reach a player who was not part
of it. The same cases test_link.mjs holds the JavaScript to.
"""

import asyncio
import datetime as dt
import sqlite3

from server.db import Sqlite
from server.link import ALPHABET, LENGTH, claim, issue_code, link, new_code, preview

PHONE, DESKTOP, STRANGER = "phone-id", "desktop-id", "stranger-id"


async def plays(rows) -> Sqlite:
    db = Sqlite().migrate()
    for _, img, _ in rows:
        await db.execute(
            "INSERT OR IGNORE INTO answers (image, lat, lng, state, filmed) VALUES (?, 34, -118, 'CA', '2018-03-20')",
            img,
        )
    for player, img, points in rows:
        await db.execute(
            "INSERT INTO plays (date, player_id, image, km, points) VALUES ('2026-08-02', ?, ?, 1.0, ?)",
            player,
            img,
            points,
        )
    return db


async def owned(db, player) -> list[tuple]:
    rows = await db.fetchall(
        "SELECT image, points FROM plays WHERE player_id = ? ORDER BY image", player
    )
    return [(r["image"], r["points"]) for r in rows]


async def test_link() -> None:
    merge = {"from": PHONE, "to": DESKTOP}

    db = await plays(
        [(PHONE, "a.jpg", 100), (PHONE, "b.jpg", 200), (DESKTOP, "c.jpg", 300)]
    )
    assert await link(db, merge) == (200, {"moved": 2})
    assert await owned(db, PHONE) == []
    assert await owned(db, DESKTOP) == [("a.jpg", 100), ("b.jpg", 200), ("c.jpg", 300)]

    # Both devices answered one round: the score on record under the target wins,
    # and the loser is gone rather than left counting twice under the old id.
    db = await plays([(PHONE, "a.jpg", 4000), (DESKTOP, "a.jpg", 10)])
    assert await link(db, merge) == (200, {"moved": 0})
    assert await owned(db, DESKTOP) == [("a.jpg", 10)]
    assert await owned(db, PHONE) == []

    db = await plays(
        [(PHONE, "a.jpg", 100), (STRANGER, "a.jpg", 500), (STRANGER, "b.jpg", 500)]
    )
    await link(db, merge)
    assert await owned(db, STRANGER) == [("a.jpg", 500), ("b.jpg", 500)], (
        "the merge reached a bystander"
    )

    db = await plays([(PHONE, "a.jpg", 100)])
    assert await link(db, {"from": PHONE, "to": PHONE}) == (200, {"moved": 0})
    assert await owned(db, PHONE) == [("a.jpg", 100)], (
        "a self-link deleted its own plays"
    )

    for bad in (
        None,
        [],
        {},
        {"from": PHONE},
        {"from": PHONE, "to": ""},
        {"from": 1, "to": DESKTOP},
    ):
        assert (await link(db, bad))[0] == 400, bad


async def test_batch_is_one_transaction() -> None:
    # The seam's promise link depends on: a failing second statement undoes the
    # first, or a half-applied merge drops plays instead of moving them.
    db = await plays([(PHONE, "a.jpg", 100)])
    try:
        await db.batch([("DELETE FROM plays",), ("INSERT INTO nowhere VALUES (1)",)])
    except sqlite3.OperationalError:
        pass
    else:
        raise AssertionError("a batch with a broken statement succeeded")
    assert await owned(db, PHONE) == [("a.jpg", 100)], "the batch half-applied"


async def marks(db, player) -> dict | None:
    return await db.fetchone(
        "SELECT alias, note, private_name, starred FROM players WHERE player_id = ?",
        player,
    )


async def test_link_keeps_marks() -> None:
    """The owner's alias, note, name and star follow a player onto the id they
    link into, by either route -- they are how a friend stays recognizable."""
    friend = {"alias": "Patient Delta", "note": "met at the meetup",
              "private_name": "Sam", "starred": 1}  # fmt: skip

    async def marked(target_row=None):
        db = await plays([(PHONE, "a.jpg", 100), (DESKTOP, "b.jpg", 300)])
        await db.execute(
            "INSERT INTO players (player_id, alias, note, private_name, starred) VALUES (?, ?, ?, ?, ?)",
            PHONE, *friend.values(),
        )  # fmt: skip
        if target_row:
            await db.execute(
                "INSERT INTO players (player_id, alias, note, private_name, starred) VALUES (?, ?, ?, ?, ?)",
                DESKTOP, *target_row.values(),
            )  # fmt: skip
        return db

    # The mover carries the marks and the target has none: all of them move.
    db = await marked()
    await link(db, {"from": PHONE, "to": DESKTOP})
    assert await marks(db, DESKTOP) == friend
    assert await marks(db, PHONE) is None, "the mover's marks were left behind"

    db = await marked()
    _, issued = await issue_code(db, {"player_id": DESKTOP})
    await claim(db, {"code": issued["code"], "from": PHONE})
    assert await marks(db, DESKTOP) == friend, "a claim dropped the marks"
    assert await marks(db, PHONE) is None

    # Both carry marks: the target's stand, the mover's fill its gaps, and a star
    # on either side survives.
    db = await marked({"alias": "Lucky Overpass", "note": None,
                       "private_name": None, "starred": 0})  # fmt: skip
    await link(db, {"from": PHONE, "to": DESKTOP})
    assert await marks(db, DESKTOP) == {
        "alias": "Lucky Overpass",
        "note": "met at the meetup",
        "private_name": "Sam",
        "starred": 1,
    }

    # Every mark the target already carries stands, the owner's name for them
    # included.
    kept = {"alias": "Lucky Overpass", "note": "regular",
            "private_name": "Alex", "starred": 1}  # fmt: skip
    db = await marked(kept)
    await link(db, {"from": PHONE, "to": DESKTOP})
    assert await marks(db, DESKTOP) == kept

    # Linking into yourself touches nothing.
    db = await marked()
    await link(db, {"from": PHONE, "to": PHONE})
    assert await marks(db, PHONE) == friend


async def codes(db) -> int:
    return len(await db.fetchall("SELECT code FROM link_codes"))


async def test_link_codes() -> None:
    """The cases test_link_codes.mjs holds the JavaScript to."""
    for _ in range(200):
        code = new_code()
        assert len(code) == LENGTH and set(code) <= set(ALPHABET), code
    assert not set("01OI") & set(ALPHABET)

    rows = [(PHONE, "a.jpg", 100), (PHONE, "b.jpg", 200), (DESKTOP, "b.jpg", 300)]
    db = await plays(rows)
    for bad in (
        None,
        {},
        {"player_id": ""},
        {"player_id": 42},
        {"player_id": "x" * 65},
    ):
        assert (await issue_code(db, bad))[0] == 400, bad
    for bad in (
        None,
        {},
        {"code": "ABCDEFGH"},
        {"from": PHONE},
        {"code": "ABCDEFG", "from": PHONE},
        {"code": "ABCDEFG0", "from": PHONE},
        {"code": 42, "from": PHONE},
        {"code": "ABCDEFGH", "from": ""},
    ):
        assert (await claim(db, bad))[0] == 400, bad

    status, issued = await issue_code(db, {"player_id": DESKTOP})
    assert status == 200
    ttl = (
        dt.datetime.fromisoformat(issued["expires_at"]) - dt.datetime.now(dt.UTC)
    ).total_seconds()
    assert 540 < ttl <= 601, ttl
    typed = f"{issued['code'][:4].lower()} - {issued['code'][4:]}"
    assert await claim(db, {"code": typed, "from": PHONE}) == (
        200,
        {"player_id": DESKTOP, "moved": 1},
    )
    assert await owned(db, PHONE) == []
    assert await owned(db, DESKTOP) == [("a.jpg", 100), ("b.jpg", 300)]
    assert (await claim(db, {"code": issued["code"], "from": "third-id"}))[0] == 404, (
        "a code worked twice"
    )
    assert await codes(db) == 0

    db = await plays(rows)
    _, first = await issue_code(db, {"player_id": DESKTOP})
    _, second = await issue_code(db, {"player_id": DESKTOP})
    assert await codes(db) == 1, "a player holds more than one live code"
    assert (await claim(db, {"code": first["code"], "from": PHONE}))[0] == 404
    assert (await claim(db, {"code": second["code"], "from": PHONE}))[0] == 200

    db = await plays(rows)
    await db.execute(
        "INSERT INTO link_codes VALUES ('ABCDEFGH', ?, '2020-01-01T00:00:00Z')", DESKTOP
    )
    assert await claim(db, {"code": "ABCDEFGH", "from": PHONE}) == (
        404,
        {"error": "unknown or expired code"},
    )
    assert len(await owned(db, PHONE)) == 2, "an expired code merged"
    assert await codes(db) == 0, "the expired code was not swept"

    db = await plays(rows)
    _, issued = await issue_code(db, {"player_id": PHONE})
    assert await claim(db, {"code": issued["code"], "from": PHONE}) == (
        200,
        {"player_id": PHONE, "moved": 0},
    )
    assert len(await owned(db, PHONE)) == 2, "a self-claim deleted its own plays"


async def test_preview() -> None:
    """A preview says what a claim would do and consumes nothing."""
    rows = [(PHONE, "a.jpg", 100), (DESKTOP, "b.jpg", 300), (DESKTOP, "c.jpg", 50)]
    db = await plays(rows)
    await db.execute(
        "INSERT INTO players (player_id, alias) VALUES (?, 'Patient Delta')", DESKTOP
    )
    _, issued = await issue_code(db, {"player_id": DESKTOP})
    for bad in (
        None,
        {},
        {"code": issued["code"]},
        {"code": "ABCDEFG0", "from": PHONE},
    ):
        assert (await preview(db, bad))[0] == 400, bad
    assert await preview(db, {"code": issued["code"].lower(), "from": PHONE}) == (
        200,
        {
            "to": {
                "name": "Patient Delta",
                "points": 350,
                "days": 1,
                "last": "2026-08-02",
            },
            "from": {
                "name": "anonymous",
                "points": 100,
                "days": 1,
                "last": "2026-08-02",
            },
            "overlap": 0,
        },
    )
    assert await codes(db) == 1, "a preview consumed the code"
    assert len(await owned(db, PHONE)) == 1, "a preview merged"
    assert (await preview(db, {"code": "ABCDEFGH", "from": PHONE}))[0] == 404
    assert await preview(db, {"code": issued["code"], "from": "nobody"}) == (
        200,
        {
            "to": {
                "name": "Patient Delta",
                "points": 350,
                "days": 1,
                "last": "2026-08-02",
            },
            "from": {"name": "anonymous", "points": 0, "days": 0, "last": None},
            "overlap": 0,
        },
    ), "a device with no plays has no standing"
    assert (await claim(db, {"code": issued["code"], "from": PHONE}))[0] == 200


async def test_preview_by_id() -> None:
    """Both ids instead of a code, and the overlap a merge would drop."""
    # PHONE and DESKTOP both answered a.jpg on 08-02, so that play is the one
    # the merge would drop. PHONE's b.jpg on 08-02 and its a.jpg on 08-03 are
    # different (date, image) pairs and would move.
    db = await plays(
        [(PHONE, "a.jpg", 100), (PHONE, "b.jpg", 200), (DESKTOP, "a.jpg", 10)]
    )
    await db.execute(
        "INSERT INTO plays (date, player_id, image, km, points) VALUES ('2026-08-03', ?, 'a.jpg', 1.0, 5)",
        PHONE,
    )
    merge = {"to": DESKTOP, "from": PHONE}
    assert await preview(db, merge) == (
        200,
        {
            "to": {"name": "anonymous", "points": 10, "days": 1, "last": "2026-08-02"},
            "from": {
                "name": "anonymous",
                "points": 305,
                "days": 2,
                "last": "2026-08-03",
            },
            "overlap": 1,
        },
    )
    # The count is exactly what the merge then drops.
    _, issued = await issue_code(db, {"player_id": DESKTOP})
    assert (await preview(db, {"code": issued["code"], "from": PHONE}))[1][
        "overlap"
    ] == 1
    assert await link(db, merge) == (200, {"moved": 2})
    assert len(await owned(db, DESKTOP)) == 3, "overlap disagreed with the merge"

    db = await plays([(PHONE, "a.jpg", 100)])
    same = await preview(db, {"to": PHONE, "from": PHONE})
    standing = {"name": "anonymous", "points": 100, "days": 1, "last": "2026-08-02"}
    assert same == (200, {"to": standing, "from": standing, "overlap": 0}), same
    assert await preview(db, {"to": STRANGER, "from": PHONE}) == (
        200,
        {
            "to": {"name": "anonymous", "points": 0, "days": 0, "last": None},
            "from": standing,
            "overlap": 0,
        },
    ), "a player with no plays has no standing"
    assert len(await owned(db, PHONE)) == 1, "a preview merged"

    for bad in (
        {"to": DESKTOP},
        {"to": "", "from": PHONE},
        {"to": DESKTOP, "from": 1},
        {"to": "x" * 65, "from": PHONE},
        {"to": None, "from": PHONE},
    ):
        assert await preview(db, bad) == (
            400,
            {"error": "expected {code, from} or {to, from}"},
        ), bad
    assert await preview(db, {"from": PHONE}) == (
        400,
        {"error": "expected {code, from}"},
    )


asyncio.run(test_link())
asyncio.run(test_link_keeps_marks())


async def test_preview_expired() -> None:
    """A preview sweeps nothing, so the expiry test is its own: a code past its
    ten minutes previews as unknown, the answer a claim would give."""
    db = await plays([(PHONE, "a.jpg", 100), (DESKTOP, "b.jpg", 300)])
    _, issued = await issue_code(db, {"player_id": DESKTOP})
    await db.execute("UPDATE link_codes SET expires_at = '2000-01-01T00:00:00Z'")
    assert await preview(db, {"code": issued["code"], "from": PHONE}) == (
        404,
        {"error": "unknown or expired code"},
    )


asyncio.run(test_preview())
asyncio.run(test_preview_expired())
asyncio.run(test_preview_by_id())
asyncio.run(test_batch_is_one_transaction())
asyncio.run(test_link_codes())
print("ok: the Python /api/link and link codes match the contract the .mjs tests hold")
