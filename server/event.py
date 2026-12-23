"""POST /api/event {kind} -- count one step of the way from the game to the
stream: the About panel opening, or a click on a stream link.

Cloudflare Web Analytics counts a visit and nothing after it, so whether a
player ever reaches the stream is otherwise a guess. A count per kind per UTC
day is all that is kept -- no player, no time, no referrer -- and the kinds
are a fixed list, so a caller cannot make the table hold anything else.
"""

KINDS = frozenset({"about", "twitch", "youtube"})

COUNT = """
  INSERT INTO page_events (kind, day, n) VALUES (?, date('now'), 1)
  ON CONFLICT (kind, day) DO UPDATE SET n = n + 1"""


async def event(db, body) -> tuple[int, dict | None]:
    kind = body.get("kind") if isinstance(body, dict) else None
    if not isinstance(kind, str) or kind not in KINDS:
        return 400, {"error": f"expected {{kind}}, one of {sorted(KINDS)}"}
    await db.execute(COUNT, kind)
    return 204, None
