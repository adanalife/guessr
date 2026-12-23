-- How often the page's way to the stream is taken: one counter per kind of
-- event per UTC day. The kinds are the About panel opening and a click on each
-- stream link (server/event.py holds the list).
--
-- A counter rather than a row per event, for two reasons. The question is "how
-- many", and a count answers it without anything to aggregate. And the route
-- that writes here is public and takes no credential, so the table must not be
-- something a loop can grow: it holds one row per kind per day however many
-- requests arrive. No player id, on purpose -- this says how many times, never
-- who.
CREATE TABLE page_events (
  kind TEXT NOT NULL,
  day TEXT NOT NULL,
  n INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (kind, day)
);
