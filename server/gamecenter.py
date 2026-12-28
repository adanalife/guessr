"""POST /api/gamecenter {player_id, game_player_id} -- the player's Game Center
standing, computed here from `plays` and submitted to Apple from here.

The client never names a score. It says which Game Center player it is signed
in as, and the server submits what the plays table says that guessr player has
earned: the lifetime total, the week's total, and how far along each
achievement is. The second board is a week rather than the game's own
month because a Game Center recurring leaderboard runs at most 30 days
and recurs only by minutes, hours or days; a Monday-to-Monday week is the
cadence that lines up exactly. A modified app can therefore submit nothing the real game did
not record, which is the whole reason the submission is server-side rather than
a `GKLeaderboard.submitScore` in the app.

A tier with no App Store Connect secrets answers `{"submitted": []}` and calls
nobody, which is what stage does.

ponytail: the game player id is taken at its word. A player who learns another's
scoped id could push their own true totals onto them, which only ever moves a
best-score board up. Add GameKit's identity-verification signature if that is
ever a problem.
ponytail: every submission goes every time, seven calls per sync. Keep the last
submitted standing per player if App Store Connect's rate limit bites.
"""

import datetime as dt

from server import rules
from server.leaderboard import in_month, real

BUNDLE_ID = "lol.dana.guessr"
# The app is on the App Store, so Game Center runs against the live
# configuration. True while a build exists only on TestFlight.
PRERELEASED = False

# Vendor identifiers, as configured in App Store Connect; app/README.md lists
# what each is. Underscores, not hyphens: Apple allows only letters, digits,
# underscores and periods.
LIFETIME = f"{BUNDLE_ID}.lifetime"
WEEKLY = f"{BUNDLE_ID}.weekly"
FIRST_PIN = f"{BUNDLE_ID}.first_pin"
BULLSEYE = f"{BUNDLE_ID}.bullseye"
GOLDEN_DAY = f"{BUNDLE_ID}.golden_day"
WEEK_STREAK = f"{BUNDLE_ID}.week_streak"
CENTURY = f"{BUNDLE_ID}.century"
PERFECT_ROUND = f"{BUNDLE_ID}.perfect_round"
PERFECT_DAY = f"{BUNDLE_ID}.perfect_day"
# A closed month finished in the board's top ten. One achievement for any
# month: Game Center's identifiers are configured ahead of time, so a
# per-month one would have to be created in App Store Connect each month.
TOP_TEN = f"{BUNDLE_ID}.top_ten"

# Five miles: the achievement reads in miles, as the app does by default.
BULLSEYE_KM = 5 * 1.609344
# Five rounds at the "success" haptic band (4000) and up.
GOLDEN_DAY_POINTS = 4000 * rules.ROUNDS_PER_GAME
STREAK_DAYS = 7
CENTURY_ROUNDS = 100
PERFECT_DAY_POINTS = rules.MAX_ROUND_SCORE * rules.ROUNDS_PER_GAME
TOP_TEN_RANK = 10

MAX_ID = 64


def parse(body) -> dict | None:
    if not isinstance(body, dict):
        return None
    ids = (body.get("player_id"), body.get("game_player_id"))
    if not all(isinstance(v, str) and 0 < len(v) <= MAX_ID for v in ids):
        return None
    return {"player_id": ids[0], "game_player_id": ids[1]}


def longest_streak(dates) -> int:
    """The longest run of consecutive dates among `dates` (ISO strings)."""
    days = sorted({dt.date.fromisoformat(d) for d in dates})
    best = run = 0
    for i, day in enumerate(days):
        run = run + 1 if i and (day - days[i - 1]).days == 1 else 1
        best = max(best, run)
    return best


def week_of(now: dt.datetime | None = None) -> tuple[int, int]:
    """The ISO week (year, number) the weekly board covers, Monday to Monday
    in UTC, which is when its Game Center occurrence turns over."""
    return (now or dt.datetime.now(dt.UTC)).date().isocalendar()[:2]


def standing(rows: list[dict], week: tuple[int, int]) -> tuple[dict, dict]:
    """(leaderboard scores, achievement percentages) for one player's plays,
    each row carrying date, km and points. Only what is worth submitting: a
    zero score or a zero percent is left out."""
    by_date: dict[str, int] = {}
    for r in rows:
        by_date[r["date"]] = by_date.get(r["date"], 0) + r["points"]
    scores = {
        LIFETIME: sum(by_date.values()),
        WEEKLY: sum(
            p
            for d, p in by_date.items()
            if dt.date.fromisoformat(d).isocalendar()[:2] == week
        ),
    }
    percents = {
        FIRST_PIN: 100 if rows else 0,
        BULLSEYE: 100 if any(r["km"] < BULLSEYE_KM for r in rows) else 0,
        GOLDEN_DAY: 100 if any(p >= GOLDEN_DAY_POINTS for p in by_date.values()) else 0,
        WEEK_STREAK: min(100, longest_streak(by_date) * 100 // STREAK_DAYS),
        CENTURY: min(100, len(rows) * 100 // CENTURY_ROUNDS),
        PERFECT_ROUND: 100
        if any(r["points"] == rules.MAX_ROUND_SCORE for r in rows)
        else 0,
        PERFECT_DAY: 100
        if any(p >= PERFECT_DAY_POINTS for p in by_date.values())
        else 0,
    }
    return {k: v for k, v in scores.items() if v}, {
        k: v for k, v in percents.items() if v
    }


async def placed_top_ten(db, player_id: str, month: str) -> bool:
    """Whether the player finished in the top ten of any month before `month`.
    A month is ranked as the monthly board ranks it, by summed points; a tie
    counts as the better rank. The running month is left out: it is not over.
    Each month is a whole-month aggregate, so the walk stops at the first one
    placed in, newest first."""
    months = await db.fetchall(
        "SELECT DISTINCT substr(date, 1, 7) AS m FROM plays WHERE player_id = ? AND substr(date, 1, 7) < ? ORDER BY m DESC",
        player_id,
        month,
    )
    for row in months:
        m = row["m"]
        above = await db.fetchone(
            f"""SELECT COUNT(*) AS n FROM (
                 SELECT p.player_id, SUM(p.points) AS points FROM plays p
                  WHERE p.date {in_month("?1")} AND {real()} GROUP BY p.player_id)
               WHERE points > (SELECT SUM(points) FROM plays WHERE player_id = ?2 AND date {in_month("?1")})""",
            m,
            player_id,
        )
        if above["n"] < TOP_TEN_RANK:
            return True
    return False


async def sync(db, body, asc, fetch, now=None) -> tuple[int, dict]:
    """Submits the player's standing and says what Apple accepted."""
    ids = parse(body)
    if not ids:
        return 400, {"error": "expected {player_id, game_player_id}"}
    if asc is None:
        return 200, {"submitted": []}

    rows = await db.fetchall(
        "SELECT date, km, points FROM plays WHERE player_id = ?", ids["player_id"]
    )
    scores, percents = standing(rows, week_of(now))
    if await placed_top_ten(db, ids["player_id"], rules.month_of(now)):
        percents[TOP_TEN] = 100
    base = {
        "bundleId": BUNDLE_ID,
        "scopedPlayerId": ids["game_player_id"],
        "preReleased": PRERELEASED,
    }
    # The score goes as a string, as Apple's own example has it.
    requests = [
        ("gameCenterLeaderboardEntrySubmissions", v, {"score": str(s)})
        for v, s in scores.items()
    ] + [
        ("gameCenterPlayerAchievementSubmissions", v, {"percentageAchieved": p})
        for v, p in percents.items()
    ]
    submitted, failed = [], {}
    for resource, vendor, value in requests:
        status = await asc.submit(
            fetch, resource, {**base, "vendorIdentifier": vendor, **value}
        )
        if status == 201:
            submitted.append(vendor)
        else:
            failed[vendor] = status
    return 200, {"submitted": submitted, **({"failed": failed} if failed else {})}
