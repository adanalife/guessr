"""The day review: look at an upcoming day with its answers, throw a round out of
it, and mark it looked-at.

GET /admin/day is /api/day with both of its rules inverted -- it serves unopened
dates and it serves coordinates -- which is why it is a separate route rather
than a flag on that one. The login in front of it is the only thing standing in
for those rules, so every handler here opens with `refusal`.

Each handler takes the resolved `Caller` (None when nobody signed in) and returns
(status, body, headers).
"""

import datetime as dt

from server import rules
from server.admin_auth import NO_STORE, refusal
from server.leaderboard import PLACEHOLDER, in_month, name_expr, real

# LEFT JOIN on answers: a round scheduled with no answer row is exactly the
# failure this view should show -- a rounds push whose answers push never ran.
ROUNDS = """SELECT d.position, d.image, r.median_km, r.radius_m, r.slug,
                   r.source_ts_sec, a.lat, a.lng, a.state, a.filmed
              FROM round_days d
              JOIN rounds r ON r.image = d.image
              LEFT JOIN answers a ON a.image = d.image
             WHERE d.date = ?
             ORDER BY d.position"""

# How far the schedule reaches and how much spare sits behind it -- either alone
# reads healthy while the other is empty, since a reject with no spares is paid
# for out of the horizon. The count is the one publish.sh reads back.
HORIZON = """SELECT MAX(date) AS date,
                    (SELECT COUNT(*) FROM rounds WHERE status = 'queued') AS queued
               FROM round_days"""

# Every round with an answer, so the page can draw the shape of the pool the day
# came out of. Rides on this response: same gate, nothing new to protect.
POOL = "SELECT a.lat, a.lng, r.status FROM rounds r JOIN answers a ON a.image = r.image"

# A replacement comes from queued surplus first, which costs nothing. With none,
# the furthest-out day is given up whole -- a four-round day is not a day -- and
# its rounds go back to the queue; a generation run buys the runway back.
QUEUED = "SELECT image FROM rounds WHERE status = 'queued' ORDER BY image LIMIT 1"
TAIL = "SELECT MAX(date) AS date FROM round_days"
TAIL_ROUNDS = "SELECT image FROM round_days WHERE date = ? ORDER BY position"
FORGET_REVIEW = "DELETE FROM day_reviews WHERE date = ?"
FROZEN = "{} is frozen: it has been played or has closed"


# A month at a glance: every scheduled date with its round count and review mark,
# and every (date, player) total for the plays in it, in the daily board's own
# order -- so a date's first row is its winner. The winner carries the owner's
# private name for them, as the boards do on the owner's surfaces. The smoke
# run's games are left out, as on the boards: it is not a player and wins nothing.
MONTH_DAYS = f"""SELECT d.date, COUNT(*) AS rounds, v.reviewed_at
                  FROM round_days d
                  LEFT JOIN day_reviews v ON v.date = d.date
                 WHERE d.date {in_month("?1")}
                 GROUP BY d.date"""
MONTH_TOTALS = f"""SELECT p.date, p.player_id, SUM(p.points) AS points,
                         {name_expr("p.player_id")} AS name,
                         n.private_name
                    FROM plays p
                    LEFT JOIN players n ON n.player_id = p.player_id
                   WHERE p.date {in_month("?1")} AND {real()}
                   GROUP BY p.date, p.player_id
                   ORDER BY p.date, points DESC, p.player_id"""


PLAYED = "SELECT 1 FROM plays WHERE date = ? LIMIT 1"
# Appended to every write of a swap, so a play recorded after the frozen check
# and before the batch turns the whole batch into a no-op.
UNPLAYED = " AND NOT EXISTS (SELECT 1 FROM plays WHERE date IN (?, ?))"


async def _frozen(db, date: str, now: dt.datetime | None) -> bool:
    """Frozen from the first play: a player mid-game cannot have a round swapped
    under them. A closed day is frozen even unplayed, as the record of what was
    on offer. An open date nobody has reached yet is still fair to change."""
    return (
        date <= rules.last_closed_date(now)
        or await db.fetchone(PLAYED, date) is not None
    )


async def preview(db, who, params, now=None) -> tuple[int, dict, dict]:
    if refused := refusal(who):
        return refused
    date = params.get("date")
    if not rules.is_calendar_date(date):
        return 400, {"error": "expected ?date=YYYY-MM-DD"}, NO_STORE

    rounds = await db.fetchall(ROUNDS, date)
    if not rounds:
        return 404, {"error": "no game is scheduled for that date"}, NO_STORE

    horizon = await db.fetchone(HORIZON)
    # Null for every day scheduled before reviews existed, which reads the same
    # as a day nobody opened -- which is what it is.
    review = await db.fetchone(
        "SELECT reviewed_at FROM day_reviews WHERE date = ?", date
    )
    return (
        200,
        {
            "date": date,
            "open": rules.is_open(date, now),
            "frozen": await _frozen(db, date, now),
            "scheduled_through": horizon["date"],
            "queued": horizon["queued"],
            "reviewed_at": review["reviewed_at"] if review else None,
            "rounds": rounds,
            "pool": await db.fetchall(POOL),
        },
        NO_STORE,
    )


async def month(db, who, params, now=None) -> tuple[int, dict, dict]:
    """GET /admin/month?month=YYYY-MM: every date of a month that has a schedule
    or plays, with its status, review mark, player count and -- once closed --
    its winner. One call for a month view that would otherwise be thirty day
    reads, each dragging the whole pool along."""
    if refused := refusal(who):
        return refused
    m = params.get("month")
    if not isinstance(m, str) or not rules.MONTH.fullmatch(m):
        return 400, {"error": "expected ?month=YYYY-MM"}, NO_STORE

    def blank(date, rounds=0, reviewed_at=None) -> dict:
        return {
            "date": date,
            "rounds": rounds,
            "reviewed_at": reviewed_at,
            "players": 0,
            "winner": None,
        }

    days = {
        r["date"]: blank(r["date"], r["rounds"], r["reviewed_at"])
        for r in await db.fetchall(MONTH_DAYS, m)
    }
    closed = rules.last_closed_date(now)
    for t in await db.fetchall(MONTH_TOTALS, m):
        day = days.setdefault(t["date"], blank(t["date"]))
        day["players"] += 1
        # An open date's standings still reorder, so it names nobody -- the
        # daily board refuses it for the same reason.
        if day["winner"] is None and t["date"] <= closed:
            day["winner"] = {
                "name": t["name"] or PLACEHOLDER,
                "private_name": t["private_name"],
                "points": t["points"],
            }
    for day in days.values():
        day["status"] = (
            "closed"
            if day["date"] <= closed
            else "open"
            if rules.is_open(day["date"], now)
            else "pending"
        )
    return (
        200,
        {"month": m, "days": sorted(days.values(), key=lambda d: d["date"])},
        NO_STORE,
    )


# One row per (date, rounds played): how many players stopped there, and how
# many of them had played an earlier date. Closed dates only -- an open date's
# players are still mid-game, which would read as drop-off.
STATS = f"""SELECT date, rounds, COUNT(*) AS players, SUM(back) AS back
              FROM (SELECT p.date, COUNT(*) AS rounds,
                           EXISTS (SELECT 1 FROM plays q
                                    WHERE q.player_id = p.player_id
                                      AND q.date < p.date) AS back
                      FROM plays p
                     WHERE p.date > ? AND p.date <= ? AND {real("p")}
                     GROUP BY p.date, p.player_id)
             GROUP BY date, rounds"""
STATS_DAYS = 30
STATS_DAYS_MAX = 366


async def stats(db, who, params, now=None) -> tuple[int, dict, dict]:
    """GET /admin/stats?days=N: the last N closed dates (thirty when unset, a
    year at most), each with how many played, how many of those had played
    before (`returning`), and how many reached each round (`reached[0]` is
    everyone, `reached[4]` finished). Counts only: no player is named."""
    if refused := refusal(who):
        return refused
    span = params.get("days") or str(STATS_DAYS)
    if not (span.isascii() and span.isdigit() and 1 <= int(span) <= STATS_DAYS_MAX):
        return (
            400,
            {"error": f"expected days from 1 to {STATS_DAYS_MAX}"},
            NO_STORE,
        )
    closed = rules.last_closed_date(now)
    since = (dt.date.fromisoformat(closed) - dt.timedelta(days=int(span))).isoformat()
    days: dict[str, dict] = {}
    for r in await db.fetchall(STATS, since, closed):
        day = days.setdefault(
            r["date"],
            {"date": r["date"], "players": 0, "returning": 0, "reached": [0] * 5},
        )
        day["players"] += r["players"]
        day["returning"] += r["back"]
        for i in range(min(r["rounds"], 5)):
            day["reached"][i] += r["players"]
    return 200, {"days": sorted(days.values(), key=lambda d: d["date"])}, NO_STORE


async def reject(db, who, body, clip_exists=None, now=None) -> tuple[int, dict, dict]:
    """POST /admin/day {date, image}: throw a round out and pull its replacement.
    Recorded as `status = 'rejected'` rather than by absence from the schedule,
    so a generation run can tell never-placed from thrown-out.

    `clip_exists` is an async `(key) -> bool` over the media store, or None where
    there is none to ask."""
    if refused := refusal(who):
        return refused
    b = body if isinstance(body, dict) else {}
    date, image = b.get("date"), b.get("image")
    if not rules.is_calendar_date(date) or not isinstance(image, str):
        return 400, {"error": "expected {date, image}"}, NO_STORE
    if await _frozen(db, date, now):
        return 409, {"error": FROZEN.format(date)}, NO_STORE

    slot = await db.fetchone(
        "SELECT position FROM round_days WHERE date = ? AND image = ?", date, image
    )
    if not slot:
        return 404, {"error": f"{image} is not scheduled on {date}"}, NO_STORE

    # Read, decide, then write once. The reads sit outside the transaction
    # because the decision branches; the writes re-check the one read a player
    # can change, that nobody has played either day.
    replacement = await db.fetchone(QUEUED)
    writes: list[tuple] = []
    unscheduled = None
    if not replacement:
        tail = (await db.fetchone(TAIL))["date"]
        # Nothing further out to borrow from. Refusing beats emptying the day
        # under review; the fix is a generation run.
        if not tail or tail <= date:
            return (
                409,
                {
                    "error": "no queued rounds and nothing scheduled past this date to take one from"
                },
                NO_STORE,
            )
        # The tail can be open, and played, in the earliest timezones.
        if await _frozen(db, tail, now):
            return 409, {"error": FROZEN.format(tail)}, NO_STORE
        unscheduled = tail
        replacement = (await db.fetchall(TAIL_ROUNDS, unscheduled))[0]
        writes += [
            (
                "UPDATE rounds SET status = 'queued' "
                "WHERE image IN (SELECT image FROM round_days WHERE date = ?)",
                unscheduled,
            ),
            ("DELETE FROM round_days WHERE date = ?", unscheduled),
            # A day given up entirely has nothing left for its review to describe.
            (FORGET_REVIEW, unscheduled),
        ]

    # A round with no media is a black pane, and this is the only path that
    # schedules a round nobody reviewed -- so it is checked before any write.
    if clip_exists and not await clip_exists(replacement["image"]):
        return (
            409,
            {
                "error": f"{replacement['image']} has no media in the bucket, so it would play as a black pane"
            },
            NO_STORE,
        )

    # One transaction: a half-applied swap leaves a four-round day. The review
    # goes in the same batch, because it described five rounds and one of them is
    # being swapped for a round nobody has looked at. UPDATE in place because
    # round_days is unique on image.
    writes += [
        (FORGET_REVIEW, date),
        ("UPDATE rounds SET status = 'rejected' WHERE image = ?", image),
        (
            "UPDATE rounds SET status = 'scheduled' WHERE image = ?",
            replacement["image"],
        ),
        (
            "UPDATE round_days SET image = ? WHERE date = ? AND position = ?",
            replacement["image"],
            date,
            slot["position"],
        ),
    ]
    days = (date, unscheduled or date)
    *_, swapped = await db.batch(
        [(sql + UNPLAYED, *args, *days) for sql, *args in writes]
    )
    if not swapped:
        tail_played = unscheduled and await db.fetchone(PLAYED, unscheduled)
        late = unscheduled if tail_played else date
        return 409, {"error": FROZEN.format(late)}, NO_STORE
    # The day given up is reported: a reject that silently shortened the horizon
    # reads as free.
    return (
        200,
        {
            "date": date,
            "position": slot["position"],
            "rejected": image,
            "replacement": replacement["image"],
            "unscheduled_day": unscheduled,
        },
        NO_STORE,
    )


async def review(db, who, body, now=None) -> tuple[int, dict, dict]:
    """POST /admin/review {date, reviewed}: mark an upcoming day looked-at, or take
    the mark back. It gates nothing -- review stays possible, never required.
    Its own route rather than a shape on reject, so a payload typo cannot do the
    other thing."""
    if refused := refusal(who):
        return refused
    b = body if isinstance(body, dict) else {}
    date, reviewed = b.get("date"), b.get("reviewed")
    if not rules.is_calendar_date(date) or not isinstance(reviewed, bool):
        return 400, {"error": "expected {date, reviewed}"}, NO_STORE
    # A frozen day's schedule can no longer be changed, so marking it would read
    # as approval of something nobody could stop.
    if await _frozen(db, date, now):
        return 409, {"error": FROZEN.format(date)}, NO_STORE
    # A typo'd date would otherwise count toward a horizon nobody looked at.
    if not await db.fetchone("SELECT 1 FROM round_days WHERE date = ? LIMIT 1", date):
        return 404, {"error": f"no game is scheduled for {date}"}, NO_STORE

    if reviewed:
        await db.execute(
            "INSERT INTO day_reviews (date) VALUES (?) "
            "ON CONFLICT (date) DO UPDATE SET reviewed_at = datetime('now')",
            date,
        )
    else:
        await db.execute(FORGET_REVIEW, date)
    # The stored timestamp, so the page shows what the database holds.
    row = await db.fetchone("SELECT reviewed_at FROM day_reviews WHERE date = ?", date)
    return (
        200,
        {"date": date, "reviewed_at": row["reviewed_at"] if row else None},
        NO_STORE,
    )
