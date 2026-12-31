// Who this browser plays as, and the one request that scores a guess.
//
// In its own module for the reason request.js and daily.js are: what the page
// sends with a guess decides whether the play is recorded, and the cases that
// matter -- a browser that refuses storage, an answer that is not a 200 -- are
// ones node can stage and a person clicking through the page will not.
import { aliasFrom } from './alias.js';
import { request } from './request.js';

// Who is playing, for the leaderboard's benefit only. Opaque and random: it is
// a way to tell two players apart, not a way to know who either of them is, and
// the generated name is carried beside it as a label rather than being this.
export const PLAYER_KEY = 'guessr-player';
// The label. Kept in its own key rather than beside the id, so rerolling a name
// cannot disturb the identity a board is keyed on.
const ALIAS_KEY = 'guessr-alias';

// randomUUID exists only in a secure context, and a phone on the tailnet loads
// the page over plain http; getRandomValues exists everywhere.
const mintId = () => crypto.randomUUID?.()
  ?? Array.from(crypto.getRandomValues(new Uint8Array(16)), b => b.toString(16).padStart(2, '0')).join('');

export function playerId() {
  try {
    let id = localStorage.getItem(PLAYER_KEY);
    if (!id) { id = mintId(); localStorage.setItem(PLAYER_KEY, id); }
    return id;
  } catch {
    // A browser that refuses storage can't keep an id, so it can't link or
    // carry a place across visits.
    return null;
  }
}

// What a daily guess is recorded under when playerId() has nothing: an id for
// this page's life. The server takes a dated guess only with an id, and an
// undated one is practice, which refuses today's rounds -- so without this a
// browser that refuses storage could not play the daily at all.
const pageId = mintId();

// The name this browser plays under, minted on first use and kept until it is
// rerolled. Absent when localStorage refuses, and a name that could not
// survive a reload is no name, so those plays place as anonymous.
export function alias(next = null) {
  try {
    if (next) localStorage.setItem(ALIAS_KEY, next);
    let name = localStorage.getItem(ALIAS_KEY);
    if (!name) { name = aliasFrom(); localStorage.setItem(ALIAS_KEY, name); }
    return name;
  } catch {
    return null;
  }
}

// Scoring is a round trip to /api/score, which holds the answers. The
// response is also where the truth coordinates come from -- so a player learns
// where the frame was only by committing a guess first.
//
// `date` is what makes a guess a daily play rather than a practice round: with
// one, the server records the result and a re-guess gets the score already on
// record; without one, nothing is stored. So practice can be replayed freely and
// the daily cannot, which is the difference the board depends on.
//
// `elapsedMs` is how long the round was on screen before the guess, stored with
// a daily play for statistics and never shown back.
export async function scoreGuess(image, latlng, date, elapsedMs) {
  const id = date && (playerId() ?? pageId);
  const res = await request('api/score', {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({
      image, lat: latlng.lat, lng: latlng.lng,
      // The handle rides with every play rather than being set once, so a
      // reroll takes effect from the next round without needing a way to
      // rewrite what is already recorded.
      ...(id ? { date, player_id: id, handle: alias(), elapsed_ms: elapsedMs } : {}),
    }),
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    const err = new Error(body.error || `scoring failed: ${res.status}`);
    // A 4xx says the request itself is the problem, so retrying it produces the
    // same answer forever. The page has to tell that apart from a dropped
    // connection, or it invites the player to keep trying something that cannot
    // work. Realistically only a badly wrong clock or a tampered client gets
    // here, but "try again" would be a lie to either.
    err.final = res.status >= 400 && res.status < 500;
    throw err;
  }
  return res.json();
}
