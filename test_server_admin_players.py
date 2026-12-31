#!/usr/bin/env python3
"""Cover the Python player half of /admin against the real migrations: who may
read a note, that a note write never touches the published alias, that a total
arrives whole or not at all, and that a board row names the same player the
public drilldown does. The cases test_admin_players.mjs, test_admin_plays.mjs and
test_admin_board_note.mjs hold the JavaScript to, behind the Twitch gate.
"""

import asyncio
import datetime as dt

from server import admin_players
from server.admin_auth import Caller
from server.admin_players import (
    MAX_NAME,
    MAX_NOTE,
    board_marks,
    board_note,
    all_guesses,
    by_date,
    find,
    group,
    note_player,
    players,
    plays,
    set_board_note,
)
from server.db import Sqlite
from server.guesses import guesses
from server.leaderboard import BOARD_CACHE, PLACEHOLDER, leaderboard

NOW = dt.datetime(2026, 8, 4, 12, tzinfo=dt.UTC)
DAY = "2026-08-03"  # the last closed date at NOW, so the daily board
OWNER = Caller("owner", "111", "dana")
MOD = Caller("mod", "222", "friend")
REGULAR, NEWCOMER, THIRD = "player-regular", "player-newcomer", "player-third"
IMAGES = ["clips/a-010000.mp4", "clips/b-020000.mp4", "clips/c-030000.mp4"]


def seeded() -> Sqlite:
    """The regular plays two days, the newcomer one day but most recently -- so
    ordering by insertion or by points comes out wrong. On DAY the newcomer
    outscores the third player, who is the only one with a scheduled round."""
    BOARD_CACHE.clear()
    d = Sqlite().migrate()
    c = d.conn
    for i, image in enumerate(IMAGES):
        c.execute(
            "INSERT INTO answers (image, lat, lng, state, filmed) VALUES (?, ?, ?, 'OR', '2018-06-12')",
            (image, 40.0 + i, -120.0 - i),
        )
    c.execute(
        "INSERT INTO rounds (image, median_km, mean_cos, batch, slug, source_ts_sec, clip_ts_sec, "
        "radius_m) VALUES (?, 1.0, 0.1, 'test', 'slug', 0, 0, 100)",
        (IMAGES[2],),
    )
    c.execute(
        "INSERT INTO round_days (date, position, image) VALUES (?, 1, ?)",
        (DAY, IMAGES[2]),
    )
    for row in [
        ("2026-08-01", REGULAR, IMAGES[0], 4000, "Amber Basin", "2026-08-01 10:00:00", None),
        ("2026-08-02", REGULAR, IMAGES[1], 3000, "Amber Basin", "2026-08-02 10:00:00", 41.5),
        (DAY, NEWCOMER, IMAGES[2], 2500, "Copper Vale", "2026-08-03 11:00:00", 42.5),
        (DAY, THIRD, IMAGES[2], 100, "Dusty Ford", "2026-08-03 10:00:00", 30.0),
    ]:  # fmt: skip
        c.execute(
            "INSERT INTO plays (date, player_id, image, km, points, handle, played_at, guess_lat, "
            "guess_lng) VALUES (?, ?, ?, 10.0, ?, ?, ?, ?, -121.0)",
            row,
        )
    return d


def rows(d: Sqlite, sql: str, *args):
    return d.conn.execute(sql, args).fetchall()


def note_of(d: Sqlite, player_id: str):
    r = rows(d, "SELECT note FROM players WHERE player_id = ?", player_id)
    return r[0][0] if r else None


async def test_gate() -> None:
    # Nobody gets 401 and a mod 403, before anything is read or written, and the
    # refusal carries none of what it declined.
    for who, code in ((None, 401), (MOD, 403)):
        d = seeded()
        calls = [
            players(d, who),
            note_player(d, who, {"player_id": REGULAR, "note": "leaked"}),
            plays(d, who, {"date": "nonsense"}),
            all_guesses(d, who),
            board_note(d, who, {"rank": "1"}, NOW),
            set_board_note(d, who, {"rank": "1"}, {"note": "leaked"}, NOW),
            board_marks(d, who, {"board": "daily"}, NOW),
        ]
        for call in calls:
            status, body, headers = await call
            assert (status, headers["cache-control"]) == (code, "no-store")
            assert set(body) == {"error"}, f"a refusal carried {body}"
        assert rows(d, "SELECT COUNT(*) FROM players")[0][0] == 0, (
            "a refused write reached the table"
        )


async def test_players() -> None:
    d = seeded()
    status, body, headers = await players(d, OWNER)
    assert (status, headers["cache-control"]) == (200, "no-store")
    listed = body["players"]
    assert [p["player_id"] for p in listed] == [NEWCOMER, THIRD, REGULAR], (
        "not ordered by who played most recently"
    )
    regular = listed[2]
    assert (regular["days"], regular["points"], regular["name"], regular["note"]) == (
        2,
        7000,
        "Amber Basin",
        None,
    )

    # Round trip, then an emptied note clears to null rather than a blank.
    status, body, _ = await note_player(
        d, OWNER, {"player_id": REGULAR, "note": "Phil's roommate"}
    )
    assert (status, body["note"]) == (200, "Phil's roommate")
    assert (await players(d, OWNER))[1]["players"][2]["note"] == "Phil's roommate"
    assert (await note_player(d, OWNER, {"player_id": REGULAR}))[1]["note"] is None
    assert note_of(d, REGULAR) is None, "an emptied note was stored as a blank"

    # An id nobody played under is refused and leaves no row.
    assert (await note_player(d, OWNER, {"player_id": "nobody", "note": "x"}))[0] == 404
    assert not rows(d, "SELECT 1 FROM players WHERE player_id = 'nobody'")

    for bad in (
        {},
        {"player_id": ""},
        {"player_id": 42},
        {"player_id": REGULAR, "note": 7},
        {"player_id": REGULAR, "note": "x" * (MAX_NOTE + 1)},
        "not an object",
    ):
        assert (await note_player(d, OWNER, bad))[0] == 400, f"{bad!r} was accepted"
    assert note_of(d, REGULAR) is None, "a refused note reached the table"

    # Days are dates, not plays: a second round on one date is still one day.
    d.conn.execute(
        "INSERT INTO plays (date, player_id, image, km, points, played_at) "
        "VALUES (?, ?, ?, 10.0, 100, '2026-08-03 09:00:00')",
        (DAY, NEWCOMER, IMAGES[0]),
    )
    newcomer = (await players(d, OWNER))[1]["players"][0]
    assert (newcomer["player_id"], newcomer["days"]) == (NEWCOMER, 1), newcomer


async def test_alias_survives() -> None:
    # The alias is published; a note write must leave it exactly where it was,
    # on the row it creates and when the note is later cleared.
    d = seeded()
    d.conn.execute(
        "INSERT INTO players (player_id, alias) VALUES (?, 'Phil')", (REGULAR,)
    )
    await note_player(d, OWNER, {"player_id": REGULAR, "note": "met at the meetup"})
    await note_player(d, OWNER, {"player_id": REGULAR, "note": ""})
    assert (
        rows(d, "SELECT alias FROM players WHERE player_id = ?", REGULAR)[0][0]
        == "Phil"
    )
    regular = (await players(d, OWNER))[1]["players"][2]
    assert (regular["name"], regular["alias"]) == ("Phil", "Phil")

    # And through the board route too, which creates the row.
    await set_board_note(d, OWNER, {"rank": "2"}, {"note": "third"}, NOW)
    d.conn.execute("UPDATE players SET alias = 'Dusty' WHERE player_id = ?", (THIRD,))
    await set_board_note(d, OWNER, {"rank": "2"}, {"note": ""}, NOW)
    assert (
        rows(d, "SELECT alias FROM players WHERE player_id = ?", THIRD)[0][0] == "Dusty"
    )


async def test_plays() -> None:
    d = seeded()
    d.conn.execute(
        "INSERT INTO players (player_id, alias, note) VALUES (?, 'Copper', 'a friend')",
        (NEWCOMER,),
    )
    for bad in (None, "", "2026-8-3", "nonsense"):
        assert (await plays(d, OWNER, {"date": bad}))[0] == 400, f"{bad!r} accepted"

    status, body, headers = await plays(d, OWNER, {"date": DAY})
    assert (status, headers["cache-control"], body["date"]) == (200, "no-store", DAY)
    top, low = body["players"]
    assert [top["total"], low["total"]] == [2500, 100], "not highest total first"
    assert (top["name"], top["alias"], top["note"]) == ("Copper", "Copper", "a friend")
    assert top["rounds"] == [
        {
            "position": 1,
            "image": IMAGES[2],
            "state": "OR",
            "km": 10.0,
            "points": 2500,
            "guess_lat": 42.5,
            "guess_lng": -121.0,
            "lat": 42.0,
            "lng": -122.0,
        }
    ]
    # A play on an image never scheduled under its date still counts, position
    # null; one recorded before 0003 has no pin and invents none.
    early = (await plays(d, OWNER, {"date": "2026-08-01"}))[1]["players"][0]
    assert (early["total"], early["rounds"][0]["position"]) == (4000, None)
    assert early["rounds"][0]["guess_lat"] is None

    # With no schedule there is no position, so played_at is the only order.
    # Inserted in neither image nor played order, so neither the key nor rowid
    # sorts them.
    replay = "2026-07-01"
    for image, at in (
        (IMAGES[1], "2026-07-01 10:00:02"),
        (IMAGES[2], "2026-07-01 10:00:00"),
        (IMAGES[0], "2026-07-01 10:00:01"),
    ):
        d.conn.execute(
            "INSERT INTO plays (date, player_id, image, km, points, played_at) "
            "VALUES (?, ?, ?, 10.0, 100, ?)",
            (replay, THIRD, image, at),
        )
    replayed = (await plays(d, OWNER, {"date": replay}))[1]["players"][0]
    assert [r["image"] for r in replayed["rounds"]] == [
        IMAGES[2],
        IMAGES[0],
        IMAGES[1],
    ], replayed


def test_group() -> None:
    # The player the LIMIT cut into is dropped, not shown short.
    def row(player, points):
        return {
            "player_id": player,
            "name": player,
            "alias": None,
            "note": None,
            "points": points,
        } | dict.fromkeys(
            ("position", "image", "state", "km", "guess_lat", "guess_lng", "lat", "lng")
        )

    cut = [row("whole", 2500), row("whole", 2500), row("cut", 4000)]
    assert [p["player_id"] for p in group(cut, True)] == ["whole"]
    assert [p["total"] for p in group(cut, False)] == [5000, 4000]
    assert group([], True) == []


async def test_board_note() -> None:
    # THE ONE THAT MATTERS: a rank names the same player the drilldown beside it
    # names, or a private note lands on somebody else. Written through this
    # route, read back by id.
    d = seeded()
    for rank, player, other in (("1", NEWCOMER, THIRD), ("2", THIRD, NEWCOMER)):
        shown = (await guesses(d, {"board": "daily", "rank": rank}, NOW))[1]
        status, saved, headers = await set_board_note(
            d, OWNER, {"rank": rank}, {"note": f"note for {rank}"}, NOW
        )
        assert (status, headers["cache-control"]) == (200, "no-store")
        assert saved["name"] == shown["name"]
        assert note_of(d, player) == f"note for {rank}"
        assert note_of(d, other) != f"note for {rank}", "the note landed twice"

    # A write answers in exactly the shape the read after it gives.
    written = (
        await set_board_note(d, OWNER, {"rank": "1"}, {"note": "from the stream"}, NOW)
    )[1]
    read = (await board_note(d, OWNER, {"rank": "1"}, NOW))[1]
    assert (
        written
        == read
        == {
            "board": "daily",
            "period": DAY,
            "rank": 1,
            "name": "Copper Vale",
            "handle": "Copper Vale",
            "note": "from the stream",
            "private_name": None,
            "starred": False,
        }
    )
    assert "player_id" not in read, "a board-addressed read handed out the id"

    # Under an alias the board shows the alias; the drawn handle still comes
    # along for the owner, so the person behind the name can be placed.
    d.conn.execute(
        "UPDATE players SET alias = 'Lucky Overpass' WHERE player_id = ?", (NEWCOMER,)
    )
    aliased = (await board_note(d, OWNER, {"rank": "1"}, NOW))[1]
    assert (aliased["name"], aliased["handle"]) == ("Lucky Overpass", "Copper Vale")

    # The monthly board addresses a player too.
    status, body, _ = await set_board_note(
        d,
        OWNER,
        {"board": "monthly", "rank": "1", "month": "2026-08"},
        {"note": "monthly regular"},
        NOW,
    )
    assert (status, body["name"]) == (200, "Amber Basin")
    assert note_of(d, REGULAR) == "monthly regular"


async def test_board_note_expect_name() -> None:
    # The write lands only while the rank still names who the caller saw there.
    d = seeded()
    top = (await board_note(d, OWNER, {"rank": "1"}, NOW))[1]["name"]
    status, body, headers = await set_board_note(
        d, OWNER, {"rank": "1"}, {"note": "moved", "expect_name": "Someone Else"}, NOW
    )
    assert (status, headers["cache-control"]) == (409, "no-store"), body
    assert rows(d, "SELECT COUNT(*) FROM players")[0][0] == 0, "a 409 still wrote"
    status, _, _ = await set_board_note(
        d, OWNER, {"rank": "1"}, {"note": "x", "expect_name": 3}, NOW
    )
    assert status == 400
    status, body, _ = await set_board_note(
        d, OWNER, {"rank": "1"}, {"note": "still here", "expect_name": top}, NOW
    )
    assert (status, body["note"]) == (200, "still here"), body
    # A player with no name is on the board as "anonymous", so that is the name
    # a caller saw and sends back.
    d.conn.execute(
        "INSERT INTO plays (date, player_id, image, km, points, played_at) "
        "VALUES (?, 'player-nameless', ?, 10.0, 4900, '2026-08-03 12:00:00')",
        (DAY, IMAGES[2]),
    )
    seen = (await board_note(d, OWNER, {"rank": "1"}, NOW))[1]["name"]
    status, body, _ = await set_board_note(
        d, OWNER, {"rank": "1"}, {"note": "no name", "expect_name": seen}, NOW
    )
    assert (seen, status, body["note"]) == ("anonymous", 200, "no name"), body
    assert note_of(d, "player-nameless") == "no name"


async def test_board_note_open_date() -> None:
    # A date still open resolves for the owner, in the plays view's order, and
    # stays refused on the public drilldown.
    d = seeded()
    today = NOW.date().isoformat()
    for player, points, handle in (
        (THIRD, 900, "Dusty Ford"),
        (REGULAR, 4000, "Amber Basin"),
    ):
        d.conn.execute(
            "INSERT INTO plays (date, player_id, image, km, points, handle, played_at, "
            "guess_lat, guess_lng) VALUES (?, ?, ?, 10.0, ?, ?, '2026-08-04 11:00:00', 40.0, -121.0)",
            (today, player, IMAGES[0], points, handle),
        )
    # The smoke run's game (its pin is exactly 40, -100) would sit between the
    # two: listed, it would push the third player to a rank the boards, which
    # leave it out, give to nobody.
    d.conn.execute(
        "INSERT INTO plays (date, player_id, image, km, points, handle, played_at, "
        "guess_lat, guess_lng) VALUES (?, 'smoke', ?, 10.0, 2000, 'Midnight Lookout', "
        "'2026-08-04 11:00:00', 40, -100)",
        (today, IMAGES[0]),
    )
    listed = (await plays(d, OWNER, {"date": today}))[1]["players"]
    assert [p["name"] for p in listed] == ["Amber Basin", "Dusty Ford"], listed
    for rank, player in enumerate(listed, 1):
        q = {"date": today, "rank": str(rank)}
        status, body, _ = await board_note(d, OWNER, q, NOW)
        assert (status, body["period"], body["name"]) == (200, today, player["name"]), (
            body
        )
    status, body, _ = await set_board_note(
        d, OWNER, {"date": today, "rank": "1"}, {"starred": True}, NOW
    )
    assert (status, body["starred"]) == (200, True), body
    assert rows(d, "SELECT player_id FROM players WHERE starred")[0][0] == REGULAR
    marks = (await board_marks(d, OWNER, {"date": today}, NOW))[1]
    assert (marks["period"], marks["rows"][0]) == (
        today,
        ["Amber Basin", None, True],
    ), marks
    assert (await guesses(d, {"date": today, "rank": "1"}, NOW))[0] == 400


async def test_board_note_refusals() -> None:
    d = seeded()
    # A rank past the board names nobody and must not fall through to the last row.
    assert (await set_board_note(d, OWNER, {"rank": "3"}, {"note": "x"}, NOW))[0] == 404
    for params, body in (
        ({"rank": "0"}, {"note": "x"}),
        ({"rank": "abc"}, {"note": "x"}),
        ({"board": "weekly", "rank": "1"}, {"note": "x"}),
        ({"rank": "1"}, {"note": 7}),
        ({"rank": "1"}, {"note": "x" * (MAX_NOTE + 1)}),
        ({"rank": "1"}, {}),
        ({"rank": "1"}, {"private_name": 7}),
        ({"rank": "1"}, {"private_name": "x" * (MAX_NAME + 1)}),
        ({"rank": "1"}, {"starred": "yes"}),
    ):
        status, _, headers = await set_board_note(d, OWNER, params, body, NOW)
        assert (status, headers["cache-control"]) == (400, "no-store"), (
            f"{params} {body} accepted"
        )
    assert rows(d, "SELECT COUNT(*) FROM players")[0][0] == 0, (
        "a refused write left a row"
    )


async def test_marks() -> None:
    # Each mark is written alone: a star leaves the note, a name leaves the
    # star, and none of them touches the published alias.
    d = seeded()
    d.conn.execute(
        "INSERT INTO players (player_id, alias, note) VALUES (?, 'Copper', 'a friend')",
        (NEWCOMER,),
    )
    await set_board_note(d, OWNER, {"rank": "1"}, {"starred": True}, NOW)
    status, body, _ = await set_board_note(
        d, OWNER, {"rank": "1"}, {"private_name": "Phil"}, NOW
    )
    assert status == 200
    assert (body["name"], body["private_name"], body["starred"], body["note"]) == (
        "Copper",
        "Phil",
        True,
        "a friend",
    ), body
    assert (
        rows(d, "SELECT alias FROM players WHERE player_id = ?", NEWCOMER)[0][0]
        == "Copper"
    )
    # The public board never learns the private name.
    public = (await leaderboard(d, {"board": "daily"}, NOW))[1]
    assert "Phil" not in str(public), public

    # The marks read lines the owner's marks up with the public rows.
    status, marks, headers = await board_marks(d, OWNER, {"board": "daily"}, NOW)
    assert (status, headers["cache-control"]) == (200, "no-store")
    assert marks["period"] == DAY
    assert marks["rows"] == [["Copper", "Phil", True], ["Dusty Ford", None, False]], (
        marks
    )
    assert [r[0] for r in marks["rows"]] == [r[0] for r in public["rows"]]

    # The best-days board carries them too, once per row a player holds, in
    # the public board's order: the regular's two days lead it.
    await set_board_note(
        d, OWNER, {"rank": "1", "date": "2026-08-02"}, {"private_name": "Reg"}, NOW
    )
    best = (await leaderboard(d, {"board": "best"}, NOW))[1]
    status, marks, _ = await board_marks(d, OWNER, {"board": "best"}, NOW)
    assert (status, marks["period"]) == (200, "all"), marks
    assert marks["rows"] == [
        ["Amber Basin", "Reg", False],
        ["Amber Basin", "Reg", False],
        ["Copper", "Phil", True],
        ["Dusty Ford", None, False],
    ], marks
    assert [r[0] for r in marks["rows"]] == [r[0] for r in best["rows"]]
    for q in ({"date": DAY}, {"month": "2026-08"}):
        assert (await board_marks(d, OWNER, {"board": "best", **q}, NOW))[0] == 400

    # An emptied name clears it; an unstar unstars.
    await set_board_note(
        d, OWNER, {"rank": "1"}, {"private_name": "", "starred": False}, NOW
    )
    read = (await board_note(d, OWNER, {"rank": "1"}, NOW))[1]
    assert (read["private_name"], read["starred"]) == (None, False), read

    assert (await board_marks(d, OWNER, {"board": "weekly"}, NOW))[0] == 400


async def test_all_guesses() -> None:
    # Bare pairs: the play from before coordinates is skipped rather than served
    # as null, and the smoke run's pin is left out.
    d = seeded()
    d.conn.execute(
        "INSERT INTO plays (date, player_id, image, km, points, played_at, guess_lat, guess_lng) "
        "VALUES (?, 'smoke', ?, 10.0, 2000, '2026-08-03 12:00:00', 40.0, -100.0)",
        (DAY, IMAGES[2]),
    )
    status, body, headers = await all_guesses(d, OWNER)
    assert (status, headers["cache-control"]) == (200, "no-store")
    assert sorted(body["guesses"]) == [
        [30.0, -121.0],
        [41.5, -121.0],
        [42.5, -121.0],
    ], body

    # Past the bound, the newest pins are the ones kept.
    admin_players.GUESS_ROWS, whole = 2, admin_players.GUESS_ROWS
    try:
        newest = (await all_guesses(d, OWNER))[1]["guesses"]
    finally:
        admin_players.GUESS_ROWS = whole
    assert newest == [[42.5, -121.0], [30.0, -121.0]], newest


async def test_find() -> None:
    d = seeded()
    assert (await find(d, None, {"name": "amber"}))[0] == 401
    assert (await find(d, MOD, {"name": "amber"}))[0] == 403
    for bad in (None, "", "   ", "x" * (MAX_NAME + 1)):
        assert (await find(d, OWNER, {"name": bad}))[0] == 400, f"{bad!r} accepted"

    # A second day for the regular's best to choose between, a smoke play that
    # must not count, and a private label on the newcomer.
    c = d.conn
    c.execute(
        "INSERT INTO plays (date, player_id, image, km, points, handle, played_at, guess_lat, "
        "guess_lng) VALUES ('2026-08-02', ?, ?, 10.0, 500, 'Amber Basin', '2026-08-02 10:01:00', "
        "41.0, -121.0)",
        (REGULAR, IMAGES[2]),
    )
    c.execute(
        "INSERT INTO plays (date, player_id, image, km, points, handle, played_at, guess_lat, "
        "guess_lng) VALUES (?, ?, ?, 10.0, 5000, 'Amber Basin', '2026-08-03 09:00:00', 40, -100)",
        (DAY, REGULAR, IMAGES[2]),
    )
    c.execute(
        "INSERT INTO players (player_id, private_name, note, starred) "
        "VALUES (?, 'Phil', 'a friend', 1)",
        (NEWCOMER,),
    )

    status, body, headers = await find(d, OWNER, {"name": " aMBer "})
    assert (status, headers["cache-control"], body["name"]) == (
        200,
        "no-store",
        "aMBer",
    )
    (regular,) = body["players"]
    assert "player_id" not in regular, "an id left the server"
    assert (regular["name"], regular["days"], regular["points"]) == (
        "Amber Basin",
        2,
        7500,
    )
    assert [(g["date"], g["total"]) for g in regular["games"]] == [
        ("2026-08-02", 3500),
        ("2026-08-01", 4000),
    ], "not newest first, or the smoke play counted"
    assert regular["best"] == {"date": "2026-08-01", "total": 4000}
    assert [r["points"] for r in regular["games"][0]["rounds"]] == [3000, 500]
    assert regular["starred"] is False and regular["note"] is None

    # The private label finds a player whose board name does not contain it.
    (phil,) = (await find(d, OWNER, {"name": "phil"}))[1]["players"]
    assert (phil["name"], phil["private_name"], phil["note"], phil["starred"]) == (
        "Copper Vale", "Phil", "a friend", True,
    )  # fmt: skip
    assert phil["games"][0]["rounds"][0]["guess_lat"] == 42.5

    # A term is text, not a pattern; and one that matches several lists them
    # most recent first.
    assert (await find(d, OWNER, {"name": "%"}))[1]["players"] == []
    both = (await find(d, OWNER, {"name": "o"}))[1]["players"]
    assert [p["name"] for p in both] == ["Copper Vale", "Dusty Ford"], both
    assert (await find(d, OWNER, {"name": "nobody"}))[1]["players"] == []

    # The row limit is each player's own: two matches with a row apiece both
    # arrive whole under a limit of two, where a shared one would call the
    # second player's only date cut and drop it.
    admin_players.PLAY_ROWS, whole = 2, admin_players.PLAY_ROWS
    try:
        both = (await find(d, OWNER, {"name": "o"}))[1]["players"]
    finally:
        admin_players.PLAY_ROWS = whole
    assert [len(p["games"]) for p in both] == [1, 1], both

    # A player's own limit still cuts: the regular's three rows fill a limit
    # of three, so the oldest date may be short, and a date that may be short
    # is dropped rather than shown.
    admin_players.PLAY_ROWS = 3
    try:
        (regular,) = (await find(d, OWNER, {"name": "amber"}))[1]["players"]
    finally:
        admin_players.PLAY_ROWS = whole
    assert [g["date"] for g in regular["games"]] == ["2026-08-02"], regular["games"]

    # A date's rounds come in the order they were dealt, whichever was played
    # first: the third player's DAY gets a second round, dealt before the one
    # already played and guessed after it.
    c.execute(
        "INSERT INTO rounds (image, median_km, mean_cos, batch, slug, source_ts_sec, clip_ts_sec, "
        "radius_m) VALUES (?, 1.0, 0.1, 'test', 'slug', 0, 0, 100)",
        (IMAGES[0],),
    )
    c.execute("UPDATE round_days SET position = 2 WHERE date = ?", (DAY,))
    c.execute(
        "INSERT INTO round_days (date, position, image) VALUES (?, 1, ?)",
        (DAY, IMAGES[0]),
    )
    c.execute(
        "INSERT INTO plays (date, player_id, image, km, points, handle, played_at, guess_lat, "
        "guess_lng) VALUES (?, ?, ?, 10.0, 7, 'Dusty Ford', '2026-08-03 10:30:00', 30.0, -121.0)",
        (DAY, THIRD, IMAGES[0]),
    )
    (third,) = (await find(d, OWNER, {"name": "dusty"}))[1]["players"]
    assert [r["position"] for r in third["games"][0]["rounds"]] == [1, 2], third

    # The longest term allowed is allowed.
    assert (await find(d, OWNER, {"name": "x" * MAX_NAME}))[0] == 200

    # A player with a label and no name on any board still reads as somebody.
    nameless = "9" * 8 + "-0000-4000-8000-000000000009"
    c.execute(
        "INSERT INTO plays (date, player_id, image, km, points, played_at, guess_lat, guess_lng) "
        "VALUES ('2026-08-01', ?, ?, 10.0, 1, '2026-08-01 08:00:00', 30.0, -121.0)",
        (nameless, IMAGES[0]),
    )
    c.execute(
        "INSERT INTO players (player_id, private_name) VALUES (?, 'Quentin')",
        (nameless,),
    )
    (quentin,) = (await find(d, OWNER, {"name": "quentin"}))[1]["players"]
    assert quentin["name"] == PLACEHOLDER, quentin

    # A loose term answers with a handful, the most recent of them.
    for i in range(admin_players.FOUND_ROWS + 2):
        c.execute(
            "INSERT INTO plays (date, player_id, image, km, points, handle, played_at, guess_lat, "
            "guess_lng) VALUES ('2026-08-01', ?, ?, 10.0, 1, ?, ?, 30.0, -121.0)",
            (f"crowd-{i}", IMAGES[0], f"Zinc Hollow {i}", f"2026-08-01 12:{i:02d}:00"),
        )
    crowd = (await find(d, OWNER, {"name": "zinc"}))[1]["players"]
    assert len(crowd) == admin_players.FOUND_ROWS and crowd[0]["name"] == (
        f"Zinc Hollow {admin_players.FOUND_ROWS + 1}"
    ), [p["name"] for p in crowd]


def test_by_date() -> None:
    def row(player, date, points):
        return {"player_id": player, "date": date, "points": points} | dict.fromkeys(
            ("position", "image", "state", "km", "guess_lat", "guess_lng", "lat", "lng")
        )

    rows = [
        row("a", "2026-08-02", 1),
        row("a", "2026-08-01", 2),
        row("b", "2026-08-02", 3),
    ]
    whole = by_date(rows, capped=False)
    assert [g["total"] for g in whole["a"]] == [1, 2] and whole["b"][0]["total"] == 3
    cut = by_date(rows, capped=True)
    assert len(cut["a"]) == 2 and cut["b"] == [], "the cut date was shown short"


async def main() -> None:
    await test_gate()
    await test_all_guesses()
    await test_players()
    await test_alias_survives()
    await test_plays()
    test_group()
    await test_board_note()
    await test_board_note_expect_name()
    await test_board_note_open_date()
    await test_board_note_refusals()
    await test_marks()
    await test_find()
    test_by_date()


asyncio.run(main())
print(
    "ok: the Python player notes match the contract the admin player tests hold, behind Twitch"
)
