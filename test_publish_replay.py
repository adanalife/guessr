"""publish.sh --top-up's three replay queries name the right clips.

The top-up hands make_rounds.py three files -- burned.txt (slugs it may not
draw), aired.txt (images that have played) and avoid.txt (places already dealt)
-- and writes each from a SELECT held inline in the script. test_exclude.py and
test_avoid.py cover the Python that reads the files; this runs the SQL that
writes them, against sqlite (D1's engine), with one clip in each state a clip
can be in. A wrong clause there ships a repeat or a short day with no error.
"""

import pathlib
import re

from server.db import Sqlite

SCRIPT = (pathlib.Path(__file__).parent / "publish.sh").read_text()
TODAY = "2027-06-01"
WINDOW = 180


def queries(script):
    """The burned, aired and avoid SELECTs, in the order the script runs them."""
    found = re.findall(r'--command="(SELECT DISTINCT [^"]*)"', script)
    assert len(found) == 3, f"expected 3 replay queries, found {len(found)}"
    return [
        q.replace("${TOPUP_REPLAY_DAYS}", str(WINDOW)).replace(
            "date('now'", f"date('{TODAY}'"
        )
        for q in found
    ]


def tier():
    """One clip per state, each at its own point; `both` holds two moments."""
    db = Sqlite().migrate().conn
    rows = [
        # slug, image, status, aired on (None = never), lat
        ("cooled", "cooled-1", "scheduled", "2026-11-01", 1.0),  # 212 days ago
        ("edge", "edge-1", "scheduled", "2026-12-03", 2.0),  # exactly 180 days ago
        ("recent", "recent-1", "scheduled", "2027-05-01", 3.0),
        ("ahead", "ahead-1", "scheduled", "2027-06-10", 4.0),
        ("queued", "queued-1", "queued", None, 5.0),
        ("rejected", "rejected-1", "rejected", None, 6.0),
        # A cooled moment beside a rejected one of the same clip.
        ("both", "both-1", "scheduled", "2026-11-02", 7.0),
        ("both", "both-2", "rejected", None, 8.0),
        # Marked scheduled but on no date: an anomaly, and not one to deal twice.
        ("stray", "stray-1", "scheduled", None, 9.0),
        # Aired long ago, then thrown out or put back in the queue: the status
        # alone keeps the clip, with no airing in the window to do it.
        ("pulled", "pulled-1", "rejected", "2026-11-03", 10.0),
        ("requeued", "requeued-1", "queued", "2026-11-04", 11.0),
    ]
    for n, (slug, image, status, aired, lat) in enumerate(rows, 1):
        db.execute(
            "INSERT INTO rounds (image, median_km, mean_cos, batch, status, slug,"
            " source_ts_sec, clip_ts_sec, radius_m) VALUES (?, 1, 1, 'b', ?, ?, 0, 0, 1)",
            (image, status, slug),
        )
        db.execute(
            "INSERT INTO answers (image, lat, lng, state, filmed) VALUES (?, ?, 0, 'XX', '2018')",
            (image, lat),
        )
        if aired:
            db.execute(
                "INSERT INTO round_days (date, position, image) VALUES (?, ?, ?)",
                (aired, n, image),
            )
    return db


def check(script):
    burned, aired, avoid = queries(script)
    db = tier()

    # Only a clip whose every moment aired, all of them outside the window, frees up.
    got = {r["slug"] for r in db.execute(burned)}
    assert got == {
        "edge",
        "recent",
        "ahead",
        "queued",
        "rejected",
        "both",
        "stray",
        "pulled",
        "requeued",
    }, got

    # Every image that has a date, cooled or not, so a freed clip returns at a new moment.
    got = {r["image"] for r in db.execute(aired)}
    assert got == {
        "cooled-1",
        "edge-1",
        "recent-1",
        "ahead-1",
        "both-1",
        "pulled-1",
        "requeued-1",
    }, got

    # Places dealt inside the window or waiting in the queue; a cooled or
    # rejected moment's place is free again.
    got = {r["lat"] for r in db.execute(avoid)}
    assert got == {2.0, 3.0, 4.0, 5.0, 11.0}, got


def main():
    check(SCRIPT)
    print(
        "ok: burned, aired and avoided lists hold the right clips in every state a clip can be in"
    )


if __name__ == "__main__":
    main()
