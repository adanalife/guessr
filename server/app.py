"""The HTTP surface: every route the game has, as one Starlette app
over the framework-free handlers beside it.

ASGI is the point of Starlette here. The same app runs under Python Workers'
`workers.asgi` connector on Cloudflare (server/worker.py) and under uvicorn
anywhere else, so moving host is a new `context`, never a new router.

`context(request) -> (db, get_clip, admins)` is asked once per request, because
on Cloudflare the bindings arrive with the request (`request.scope["env"]`) and
not at import. Anywhere they are fixed it is a lambda returning the same three.
`fetch` is the outbound-HTTP seam /api/live, the admin gate and the Game Center
submission share. `asc(request)` is the App Store Connect client for the tier's
secrets, or None where there are none, which switches /api/gamecenter off.
`discord(request)` is `(webhook_url, tier)` for a tier that can forward a
player's coordinate report, or None, which answers /api/report with a 503.
`report(request, exc)` hears every exception no handler caught, before the 500
goes out; a failure inside it is swallowed, so reporting can never change the
answer a caller gets.

Everything under /admin is gated before routing, so a caller who is not the
owner learns nothing about which admin paths exist or which methods they take:
401 or 403 for all of it. The Worker also receives /admin/ itself, which no
page answers: the console and tempomat are the admin surfaces, and they call the
routes below.

A handler answers (status, body[, headers]). A dict body is JSON; anything else
is a clip's: bytes, an async iterator of bytes, or None for no body.
"""

from types import SimpleNamespace

from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.requests import Request
from starlette.responses import (
    JSONResponse,
    PlainTextResponse,
    Response,
    StreamingResponse,
)
from starlette.routing import Route

from server import (
    admin_day,
    admin_players,
    clips,
    day,
    event,
    gamecenter,
    guesses,
    leaderboard,
    link,
    near,
    progress,
)
from server import live, report as reports, rules, score, stats
from server.admin_auth import caller, refusal


async def _body(request):
    """The JSON body, or None for one that is absent or will not parse -- which
    every handler meets with the same 400 as a well-formed body saying nothing."""
    try:
        return await request.json()
    except (ValueError, RecursionError):  # RecursionError: nesting too deep
        return None


async def _exists(get_clip, key: str) -> bool:
    # ponytail: a GET whose body is never read, since the seam has no HEAD; add
    # one to the seam if R2 bills the difference.
    return await get_clip(key, {}) is not None


def respond(status: int, body, headers: dict | None = None) -> Response:
    if isinstance(body, dict):
        return JSONResponse(body, status, headers)
    if body is None or isinstance(body, bytes):
        return Response(body, status, headers)
    return StreamingResponse(body, status, headers)


# (path, method, handler). `r` carries what the request resolved to: db,
# get_clip, fetch, asc, discord, params, headers, body (POST only) and who (the gate's
# admitted caller, under /admin/ only).
ROUTES = [
    ("/api/day", "GET", lambda r: day.day(r.db, r.params)),
    ("/api/guesses", "GET", lambda r: guesses.guesses(r.db, r.params)),
    ("/api/leaderboard", "GET", lambda r: leaderboard.leaderboard(r.db, r.params)),
    ("/api/live", "GET", lambda r: live.live(r.fetch)),
    ("/api/near", "GET", lambda r: near.near(r.db, r.params)),
    (
        "/api/score",
        "POST",
        lambda r: score.score(
            r.db, r.body, client=rules.client_of(r.headers.get("user-agent"))
        ),
    ),
    ("/api/progress", "POST", lambda r: progress.progress(r.db, r.body)),
    ("/api/stats", "POST", lambda r: stats.stats(r.db, r.body)),
    ("/api/event", "POST", lambda r: event.event(r.db, r.body)),
    (
        "/api/gamecenter",
        "POST",
        lambda r: gamecenter.sync(r.db, r.body, r.asc, r.fetch),
    ),
    (
        "/api/report",
        "POST",
        lambda r: reports.report(r.db, r.body, r.discord, r.fetch),
    ),
    ("/api/link", "POST", lambda r: link.link(r.db, r.body)),
    ("/api/link/code", "POST", lambda r: link.issue_code(r.db, r.body)),
    ("/api/link/claim", "POST", lambda r: link.claim(r.db, r.body)),
    ("/api/link/preview", "POST", lambda r: link.preview(r.db, r.body)),
    ("/admin/day", "GET", lambda r: admin_day.preview(r.db, r.who, r.params)),
    (
        "/admin/day",
        "POST",
        lambda r: admin_day.reject(
            r.db, r.who, r.body, lambda key: _exists(r.get_clip, key)
        ),
    ),
    ("/admin/month", "GET", lambda r: admin_day.month(r.db, r.who, r.params)),
    ("/admin/stats", "GET", lambda r: admin_day.stats(r.db, r.who, r.params)),
    ("/admin/review", "POST", lambda r: admin_day.review(r.db, r.who, r.body)),
    ("/admin/players", "GET", lambda r: admin_players.players(r.db, r.who)),
    (
        "/admin/players",
        "POST",
        lambda r: admin_players.note_player(r.db, r.who, r.body),
    ),
    ("/admin/plays", "GET", lambda r: admin_players.plays(r.db, r.who, r.params)),
    ("/admin/player", "GET", lambda r: admin_players.find(r.db, r.who, r.params)),
    ("/admin/guesses", "GET", lambda r: admin_players.all_guesses(r.db, r.who)),
    (
        "/admin/board-note",
        "GET",
        lambda r: admin_players.board_note(r.db, r.who, r.params),
    ),
    (
        "/admin/board-note",
        "POST",
        lambda r: admin_players.set_board_note(r.db, r.who, r.params, r.body),
    ),
    (
        "/admin/board-marks",
        "GET",
        lambda r: admin_players.board_marks(r.db, r.who, r.params),
    ),
]

# The clip route answers every method itself, 405 included.
EVERY_METHOD = ["GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]


def make_app(
    context,
    fetch,
    asc=lambda request: None,
    report=None,
    discord=lambda request: None,
) -> Starlette:
    def route(path: str, method: str, handler) -> Route:
        async def endpoint(request):
            db, get_clip, _ = context(request)
            r = SimpleNamespace(
                db=db,
                get_clip=get_clip,
                fetch=fetch,
                asc=asc(request),
                discord=discord(request),
                params=request.query_params,
                headers=request.headers,
                body=await _body(request) if method == "POST" else None,
                who=request.scope.get("state", {}).get("who"),
            )
            return respond(*await handler(r))

        return Route(path, endpoint, methods=[method])

    async def clip(request):
        _, get_clip, _ = context(request)
        return respond(
            *await clips.clip(
                get_clip,
                request.method,
                request.path_params["name"],
                dict(request.headers),
            )
        )

    async def server_error(request, exc):
        if report is not None:
            try:
                await report(request, exc)
            except Exception:  # noqa: BLE001 -- see the module docstring
                pass
        return PlainTextResponse("Internal Server Error", 500)

    return Starlette(
        exception_handlers={Exception: server_error},
        routes=[
            *(route(*r) for r in ROUTES),
            Route("/clips/{name:path}", clip, methods=EVERY_METHOD),
        ],
        middleware=[Middleware(AdminGate, context=context, fetch=fetch)],
    )


class AdminGate:
    """Asks Twitch who is calling anything under /admin, and answers the
    refusal itself unless it is the owner. The admitted caller rides on the
    scope's state for the handler, which checks it again as its first line."""

    def __init__(self, app, context, fetch):
        self.app, self.context, self.fetch = app, context, fetch

    async def __call__(self, scope, receive, send):
        path = scope.get("path", "")
        if scope["type"] == "http" and (path == "/admin" or path.startswith("/admin/")):
            request = Request(scope)
            _, _, admins = self.context(request)
            who = await caller(request.headers.get("authorization"), self.fetch, admins)
            if refused := refusal(who):
                return await respond(*refused)(scope, receive, send)
            scope.setdefault("state", {})["who"] = who
        await self.app(scope, receive, send)
