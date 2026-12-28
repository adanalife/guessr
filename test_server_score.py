#!/usr/bin/env python3
"""Cover the Python /api/score: the scoring curve, the guess and play validators,
the play window, and the handler's guards against a real schema.

The same cases test_score.mjs holds the JavaScript to, because both handlers
serve the same contract until the port is finished. Every one of these fails
silently if it breaks: a wrong distance still returns plausible points, and a
validator that lets a non-number through scores it as a perfect guess.

Also holds the copy of what the Python cannot import from the page -- the
play-window hours -- identical to web/.
"""

import asyncio
import datetime as dt
import math
import re
from pathlib import Path

from server import rules
from server.db import Sqlite
from server.score import nearest_reveal, score

WEB = Path(__file__).parent / "web"
SF = {"lat": 37.7749, "lng": -122.4194}
NYC = {"lat": 40.7128, "lng": -74.0060}

# The hours agree with the page: an hour off by one is a play the page offers
# and this refuses.
daily_js = (WEB / "daily.js").read_text()
for name in ("OPENS_UTC_HOUR", "CLOSES_UTC_HOUR", "ROUNDS_PER_GAME"):
    js = int(re.search(rf"const {name} = (\d+);", daily_js).group(1))
    assert js == getattr(rules, name), f"{name} differs from web/daily.js"

# ~4130 km great-circle; 1% covers the earth-radius choice.
sf_to_nyc = rules.haversine_km(SF, NYC)
assert abs(sf_to_nyc - 4130) < 41, sf_to_nyc
assert rules.haversine_km(SF, SF) == 0
assert rules.haversine_km(SF, NYC) == rules.haversine_km(NYC, SF)
assert rules.haversine_km({"lat": 0, "lng": 179}, {"lat": 0, "lng": -179}) < 250

assert rules.score_for(0) == rules.MAX_ROUND_SCORE
assert rules.score_for(sf_to_nyc) < 50
for near, far in ((0, 1), (1, 10), (10, 100), (100, 1000)):
    assert rules.score_for(near) > rules.score_for(far), (near, far)

good = {"image": "clips/a.mp4", "lat": 40, "lng": -100}
assert rules.parse_guess(good) == good
assert rules.parse_guess({**good, "extra": "ignored"}) == good
for bad in [
    None,
    "string",
    42,
    [],
    {},
    {**good, "lat": "40"},
    {**good, "lat": None},
    {**good, "lat": True},  # an int to Python, not a latitude
    {k: v for k, v in good.items() if k != "lng"},
    {**good, "lat": math.nan},  # Python's json accepts a bare NaN
    {**good, "lng": math.inf},
    {**good, "lat": 10**400},  # too big for a float, still just out of range
    {**good, "lat": 91},
    {**good, "lat": -91},
    {**good, "lng": 181},
    {**good, "lng": -181},
    {**good, "image": ""},
    {**good, "image": 42},
    {**good, "image": "x" * 201},
]:
    assert rules.parse_guess(bad) is None, bad
for edge in (
    {"lat": 90},
    {"lat": -90},
    {"lng": 180},
    {"lng": -180},
    {"lat": 0.0, "lng": 0},
):
    assert rules.parse_guess({**good, **edge}), edge

play = {"date": "2026-08-01", "player_id": "a3f1c2d4-0000-4000-8000-000000000000"}
assert rules.parse_play(play) == {
    "date": play["date"],
    "player_id": play["player_id"],
    "handle": None,
    "elapsed_ms": None,
}
assert not rules.is_play(good)
assert rules.is_play(play)
assert rules.parse_play(good) is None
assert rules.is_play({**play, "date": "yesterday"})
assert rules.parse_play({**play, "date": "yesterday"}) is None
assert rules.is_play({**play, "date": None}), "a null date is still a play that failed"

alias = "Amber Arroyo"
assert rules.parse_play({**play, "handle": f"  {alias}  "})["handle"] == alias
for blank in ("", "   ", None):
    assert rules.parse_play({**play, "handle": blank})["handle"] is None
assert rules.parse_play({**play, "handle": 42}) is None
for forged in [
    "GO WATCH SOMEONE ELSE",
    "Jason",
    "Amber",
    "Arroyo Amber",
    "Amber Arroyo Basin",
    "Amber  Arroyo",
    "amber Arroyo",
    "<script>alert(1)</script>",
    "x" * 200,
]:
    kept = rules.parse_play({**play, "handle": forged})
    assert kept and kept["handle"] is None, forged
for adjective in rules.ADJECTIVES:
    for noun in rules.NOUNS:
        name = f"{adjective} {noun}"
        assert rules.parse_play({**play, "handle": name})["handle"] == name
        assert len(name) <= rules.MAX_HANDLE, name

for bad in [
    {**play, "date": "2026-8-1"},
    {**play, "date": "2026-13-01"},
    {**play, "date": "2026-01-32"},
    {**play, "date": "2026-02-31"},
    {**play, "date": "2026-02-29"},
    {**play, "date": "9999-12-31"},
    {**play, "date": "01-08-2026"},
    {**play, "date": "2026-08-01T00:00:00Z"},
    {**play, "date": "2026-08-01\n"},  # re.match's $ would let this through
    {**play, "date": "٢٠٢٦-٠٨-٠١"},  # Arabic-Indic digits, which \d matches
    {**play, "date": 20260801},
    {**play, "date": None},
    {**play, "player_id": ""},
    {**play, "player_id": 42},
    {**play, "player_id": "x" * 65},
    {"date": play["date"]},
]:
    assert rules.parse_play(bad) is None, bad
assert rules.parse_play({**play, "date": "2028-02-29"})

# Think time is client-reported, so a bad one is dropped, never a 400: a wrong
# clock must not cost a player the round.
for sent, kept in [
    (12345, 12345),
    (0, 0),
    (1500.7, 1500),
    (rules.MAX_ELAPSED_MS, rules.MAX_ELAPSED_MS),
    (rules.MAX_ELAPSED_MS + 1, None),
    (-1, None),
    (True, None),  # an int to Python, not a duration
    ("12345", None),
    (math.nan, None),
    (math.inf, None),
    (10**400, None),  # too big for a float
    (None, None),
]:
    parsed = rules.parse_play({**play, "elapsed_ms": sent})
    assert parsed and parsed["elapsed_ms"] == kept, (sent, parsed)


# The window's edges, in UTC: opens 10:00 the day before, closes 12:00 the day
# after, half-open.
def at(s: str) -> dt.datetime:
    return dt.datetime.fromisoformat(s).replace(tzinfo=dt.UTC)


assert not rules.is_open("2026-03-01", at("2026-02-28T09:59:59"))
assert rules.is_open("2026-03-01", at("2026-02-28T10:00:00"))
assert rules.is_open("2026-03-01", at("2026-03-02T11:59:59"))
assert not rules.is_open("2026-03-01", at("2026-03-02T12:00:00"))
assert rules.is_open("2026-12-31", at("2027-01-01T11:00:00")), (
    "the window crosses a year"
)


async def handler() -> None:
    db = Sqlite().migrate()
    mine, theirs, loose = (
        "clips/a-010000.mp4",
        "clips/b-020000.mp4",
        "clips/c-030000.mp4",
    )
    today = dt.datetime.now(dt.UTC).date().isoformat()
    other = (dt.datetime.now(dt.UTC).date() - dt.timedelta(days=5)).isoformat()
    for i, image in enumerate((mine, theirs, loose)):
        await db.execute(
            """INSERT INTO rounds (image, median_km, mean_cos, batch, slug, source_ts_sec,
                                   clip_ts_sec, radius_m)
               VALUES (?, 10, 0.07, 'test', 'slug', 20, 20, 60)""",
            image,
        )
        await db.execute(
            "INSERT INTO answers (image, lat, lng, state, filmed) VALUES (?, 40, -100, 'CA', '2018-01-01')",
            image,
        )
        if i < 2:
            await db.execute(
                "INSERT INTO round_days (date, position, image) VALUES (?, 1, ?)",
                (today, other)[i],
                image,
            )

    pid = "a3f1c2d4-0000-4000-8000-000000000000"

    def guess(image, date=None, lat=40.0, **extra):
        body = {"image": image, "lat": lat, "lng": -100, **extra}
        if date:
            body |= {"date": date, "player_id": pid}
        return score(db, body)

    assert (await score(db, None))[0] == 400, "an unparsed body is a 400"
    assert (await score(db, {**good, "date": "nope"}))[0] == 400
    assert (await guess("clips/none.mp4"))[0] == 404
    assert (await guess(mine, other))[0] == 403, "a closed date took a play"
    # The closed date's own round: in its draw, so the window is all that refuses.
    assert await guess(theirs, other) == (403, {"error": "that day is closed"})
    assert await db.fetchone("SELECT 1 FROM plays") is None, "a refused play was kept"

    status, body = await guess(mine, today, handle="Amber Arroyo", elapsed_ms=8200)
    assert status == 200 and body["recorded"] and body["points"] == 5000, body
    assert "client" not in body, "the client bucket is stored, never served"
    assert "elapsed_ms" not in body, "think time is stored, never served"
    assert (body["streak"], body["streak_date"]) == (0, None), (
        "one round is no finished day"
    )
    assert (body["lat"], body["lng"], body["state"], body["filmed"]) == (
        40,
        -100,
        "CA",
        "2018-01-01",
    )
    assert (await guess(theirs, today))[0] == 403, (
        "another date's round scored against today"
    )
    assert (await guess(loose, today))[0] == 403, "an unscheduled round was a play"

    # First write wins: a worse replay reports the stored score and writes nothing.
    status, replay = await guess(mine, today, lat=45.0)
    assert status == 200 and replay["points"] == 5000 and replay["km"] == 0, replay
    rows = await db.fetchall(
        "SELECT handle, guess_lat, guess_lng, client, elapsed_ms FROM plays"
    )
    assert rows == [
        {
            "handle": "Amber Arroyo",
            "guess_lat": 40,
            "guess_lng": -100,
            "client": None,
            "elapsed_ms": 8200,
        }
    ], rows

    # The caller's platform bucket rides on the row; a replay keeps the first.
    body = {"image": loose, "lat": 40.0, "lng": -100, "date": today, "player_id": pid}
    await db.execute(
        "INSERT INTO round_days (date, position, image) VALUES (?, 2, ?)", today, loose
    )
    assert (await score(db, body, client="ipados"))[0] == 200
    assert (await score(db, body, client="web"))[0] == 200
    assert await db.fetchone(
        "SELECT client, elapsed_ms FROM plays WHERE image = ?", loose
    ) == {"client": "ipados", "elapsed_ms": None}, "an absent think time is NULL"
    for ua, bucket in [
        (None, None),
        ("", None),
        ("Mozilla/5.0 (iPhone; CPU iPhone OS 26_0 like Mac OS X) Safari/605.1", "web"),
        ("Guessr/1.13.0 (iOS 26.0)", "ios"),
        ("Guessr/1.13.0 (iPadOS 26.1)", "ipados"),
        ("Guessr/1.13.0 (macOS 26.0)", "mac"),
        ("Guessr/1.13.0 (tvOS 26.0)", "app"),
        ("Guessr/226 CFNetwork/3826.600.41 Darwin/25.0.0", "app"),
    ]:
        assert rules.client_of(ua) == bucket, (ua, bucket)

    # Practice scores only a round from a closed date, which is all
    # /api/day?practice deals; anything else leaks an unplayed round's answer.
    status, practice = await guess(theirs)
    assert status == 200 and practice["recorded"] is False, (
        "a closed day's round was refused as practice"
    )
    assert (await guess(mine))[0] == 403, (
        "an undated guess read the answer to a round whose day is still open"
    )
    assert (await guess(loose))[0] == 403, (
        "an undated guess read the answer to a round nothing has scheduled yet"
    )
    assert practice["reveal"] is None, "a reveal was offered with no stills at all"


async def reveals() -> None:
    """The nearest still within REVEAL_KM, widened for latitude, never at the score's expense."""
    db = Sqlite().migrate()
    for image, lat, lng in (
        ("2000_-5000.jpg", 40.00, -100.00),
        ("2000_-4999.jpg", 40.01, -99.98),
        # ~22 km east at 48N: inside the cap, outside a window that forgot to
        # widen longitude by 1/cos(lat).
        ("2400_-5985.jpg", 48.0, -119.7),
    ):
        await db.execute(
            "INSERT INTO reveals (image, lat, lng) VALUES (?, ?, ?)", image, lat, lng
        )
    near = await nearest_reveal(db, {"lat": 40.009, "lng": -99.981})
    assert near["image"] == "reveals/2000_-4999.jpg" and near["km"] < 0.2, near
    north = await nearest_reveal(db, {"lat": 48.0, "lng": -120.0})
    assert north and north["image"] == "reveals/2400_-5985.jpg", north
    # Past the cap, and off the corner of the square window: nothing.
    for pin in (
        {"lat": 40.0, "lng": -99.6},
        {"lat": 25, "lng": -80},
        {"lat": 40.2, "lng": -99.74},
    ):
        assert await nearest_reveal(db, pin) is None, pin

    # A tier whose deploy is ahead of its migrations has no reveals table: no
    # reveal, not a thrown query taking the score down with it.
    bare = Sqlite()
    bare.conn.execute("CREATE TABLE answers (image TEXT, lat REAL, lng REAL)")
    assert await nearest_reveal(bare, {"lat": 40, "lng": -100}) is None


asyncio.run(handler())
asyncio.run(reveals())
print("ok: the Python scorer matches the contract test_score.mjs holds")
